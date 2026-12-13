"""Optimize the native seekable Zstandard project while preserving the block boundaries."""
import os,sys,time,threading,zstandard as z,struct,numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import islice
def table(r):
 r.seek(-9,2)
 n,flag,magic=struct.unpack('<IBI',r.read(9))
 assert flag==0 and magic==0x8f92eab1
 r.seek(-17-8*n,2);pos=r.tell()
 assert struct.unpack('<II',r.read(8))==(0x184d2a5e,9+8*n)
 sizes=np.frombuffer(r.read(8*n),'<u4').reshape(-1,2).copy()
 assert sizes[:,0].sum()==pos
 r.seek(0)
 return sizes
def optimize(src,dest,level=16,threads=6,skip=1):
 t0=time.monotonic()
 local=threading.local()
 def process(item):
  i,p,s=item
  if not hasattr(local,'d'):
   local.d=z.ZstdDecompressor()
   local.c=z.ZstdCompressor(level=level,write_checksum=False)
  if len(p)>.972*s or len(p)<128 or s<380:return i,p
  v=local.d.decompress(p)
  assert len(v)==s
  data=local.c.compress(v)
  assert local.d.decompress(data)==v
  return i,(data if len(data)<len(p) else p)
 with src.open('rb') as r:
  sizes=table(r)
  n=len(sizes);news=sizes.copy()
  out=dest.open('wb') if skip==1 else None
  start=0;end=0
  def items():
   for i,(k,s) in enumerate(sizes):
    if i%skip==0:yield i,r.read(int(k)),int(s)
    else:r.seek(int(k),1)
  with ThreadPoolExecutor(max_workers=threads) as pool:
   it=items()
   while True:
    batch=list(islice(it,threads*14))
    if not batch:break
    for i,p in pool.map(process,batch):
     start+=int(sizes[i,0]);end+=len(p)
     if out:out.write(p)
     news[i,0]=len(p)
    print('%5d / %5d   %.1fs    %.1f  →  %.1f MiB  / %.2f%%'%(i+1,n,time.monotonic()-t0,start/2**20,end/2**20,100*end/start),flush=True)
  if out:
   out.write(struct.pack('<II',0x184d2a5e,9+8*n))
   out.write(news.tobytes(order='C'))
   out.write(struct.pack('<IBI',n,0,0x8f92eab1))
   out.close()
 if skip==1:
  def fingerprint(path):
   dc=z.ZstdDecompressor()
   h=sha256()
   with path.open('rb') as inp:
    for k,s in table(inp):h.update(dc.decompress(inp.read(int(k))))
   return h.hexdigest()
  orig=fingerprint(src)
  assert fingerprint(dest)==orig
  print('SHA256 of the uncompressed Blender data, source and optimized edition',orig)
if __name__=='__main__':optimize(Path(sys.argv[1]),Path(sys.argv[2]),*map(int,sys.argv[3:]))
