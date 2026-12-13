"""Give our headless Blender file a file-browser preview, preserving every saved block."""
from pathlib import Path
import os, sys, struct, shutil, subprocess
import zstandard as zstd
from hashlib import sha256
from compress import table
root=Path(__file__).resolve().parent
def rgba(path):
 return subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(path),'-vf','vflip','-frames:v','1','-pix_fmt','rgba','-threads','1','-f','rawvideo','-'])
def png_block(path,oldmem):
 pixels=rgba(path)
 assert len(pixels)==256*256*4
 return struct.pack('<4siQiiii',b'TEST',len(pixels)+8,oldmem,0,1,256,256)+pixels
def stamp(src,dst,preview):
 assert not dst.exists() and src!=dst
 dc=zstd.ZstdDecompressor()
 with src.open('rb') as r:
  sizes=table(r)
  data=dc.decompress(r.read(int(sizes[0,0])))
  assert data.startswith(b'BLENDER-v405REND')
  rendered=struct.unpack('<4siQii',data[12:36])
  assert rendered[0]==b'REND'
  pos=36+rendered[1]
  assert data[pos:pos+4]==b'GLOB'
  thumb=png_block(preview,rendered[2])
  block=data[:pos]+thumb+data[pos:]
  out=zstd.ZstdCompressor(level=10).compress(block)
  assert dc.decompress(out)==block
  sizes[0]=[len(out),len(block)]
  n=len(sizes)
  with dst.open('xb') as w:
   w.write(out)
   left=int(sizes[1:,0].sum())
   check=sha256()
   while left>0:
    p=r.read(min(16*1024*1024,left)); assert p
    check.update(p);w.write(p)
    left-=len(p)
   w.write(struct.pack('<II',0x184d2a5e,9+8*n))
   w.write(sizes.tobytes(order='C'))
   w.write(struct.pack('<IBI',n,0,0x8f92eab1))
 print('Compressed animation data',check.hexdigest(),flush=True)
 srcA=sha256();srcB=sha256()
 with src.open('rb') as raw,dst.open('rb') as final:
  t0=table(raw);t1=table(final)
  assert (t0[1:]==t1[1:]).all()
  for idx,((n0,s0),(n1,s1)) in enumerate(zip(t0,t1)):
   e=dc.decompress(raw.read(int(n0)))
   f=dc.decompress(final.read(int(n1)))
   assert len(e)==s0 and len(f)==s1
   if idx==0:
    assert f[pos:pos+len(thumb)]==thumb
    f=f[:pos]+f[pos+len(thumb):]
   assert e==f
   srcA.update(e);srcB.update(f)
 assert srcA.digest()==srcB.digest()
 print('All original Blender blocks unchanged',srcA.hexdigest(),flush=True)
 for v in ['4.5.4','4.5.17']:
  name=root/'previews'/'thumb'/('read-'+v+'.png')
  ret=subprocess.run([str(root/'bin'/('blender-'+v+'-linux-x64')/'blender-thumbnailer'),str(dst),str(name)],check=True)
  assert rgba(name)==rgba(preview)
  print('Blender thumbnail test',v,'OK')
 print('Saved',dst.stat().st_size,'bytes',flush=True)
if __name__=='__main__':
 stamp(root/'scene'/'REEF.blend',root/'scene'/'OPAL.blend',root/'previews'/'thumb'/'01b.png')
