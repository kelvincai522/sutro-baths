"""Derive a new display master, non-destructively, with a noise residual bounded
by motion confidence. The input exposure and the keyed timing never change."""
from hold import *
from transfer import Segment,verify
from functools import lru_cache
from hashlib import sha256
from argparse import ArgumentParser
import time,shutil
from datetime import datetime,timezone
@lru_cache(5)
def read_image(f,src):
 p=src/('%04d.gbr'%f)
 meta,data=verify(f,p)
 a=np.frombuffer(data,dtype='<u2').reshape(3,2160,3840)
 rgb=np.float32(cv2.merge([a[2],a[0],a[1]]))*(1./65535.)
 return rgb,meta
def stage(f,seg,tag='G',overwrite=False,ratio=.578,dim=1536,detail=.591):
 start=time.monotonic()
 key='%04d'%f
 out=ROOT/'digital'/tag/(key+'.gbr')
 m=out.with_suffix('.json');viz=ROOT/'previews'/('view'+tag)/(key+'.jpg')
 cache=out.with_name('.temp-'+out.name)
 if not overwrite and out.exists() and viz.exists() and m.exists():return -1
 # Fade the corrective residual away entirely through highly refractive frames and first/final exposures.
 weight=min(1.,(f-1)*.42,(1440-f)*.42, max(0.,(446-f)*.082,(f-530)*.074))
 frs=[f-1,f,f+1] if weight>0 else [f]
 if any(not seg.frame(j).with_suffix('.json').exists() for j in frs):return 0
 pix,meta=read_image(f,seg.frame(f).parent)
 meta=meta.copy()
 out.parent.mkdir(exist_ok=True,parents=True)
 viz.parent.mkdir(exist_ok=True,parents=True)
 meta.update(based_on=[seg.frame(j).parent.name for j in frs],before_hash=meta['crc'],temporal=round(float(weight*ratio),5),dim=dim)
 if weight>0:
  a,r=read_image(f-1,seg.frame(f-1).parent)
  c,s=read_image(f+1,seg.frame(f+1).parent)
  q=compare(a,pix,c,dim=dim,ratio=ratio*weight,detail=detail)
  assert np.isfinite(q).all()
  dx=lum(q)-lum(pix)
  lev=(dx.std()*255.,abs(dx).max()*255.)
  meta.update(delta=round(float(lev[0]),6),bound=round(float(lev[1]),5),adjacent=[r['crc'],s['crc']])
  if lev[1]>3.81:raise ValueError((f,lev))
  del dx
  p=viz.with_name('.temp-'+viz.name)
  write(p,shrink(q,1280),96)
  p.replace(viz)
  v=np.empty((3,2160,3840),dtype='<u2')
  q*=65535.;q+=.5
  for i,j in enumerate((1,2,0)):v[i]=q[:,:,j]
  with cache.open('wb') as fh:fh.write(v.data)
  assert cache.stat().st_size==3840*2160*6
  meta['crc']=sha256(v.data).hexdigest()
 else:
  meta.update(delta=0.,bound=0.)
  shutil.copyfile(seg.frame(f),cache)
  shutil.copyfile(ROOT/'previews'/('view'+seg.frame(f).parent.name)/(key+'.jpg'),viz)
 cache.replace(out)
 meta.update(held=datetime.now(timezone.utc).isoformat(timespec='seconds'),elapsed=round(time.monotonic()-start,3))
 temp=m.with_name('.temp-'+m.name)
 temp.write_text(json.dumps(meta,indent=2)+'\n')
 temp.replace(m)
 print(tag,key,'%.2fs'%meta['elapsed'],'RMS %.3f Max %.3f'%(meta['delta'],meta['bound']),flush=True)
 return 1
def run(args):
 t0=time.monotonic()
 src=Segment(args.start,args.end,args.source,args.overrides)
 count=0
 assert args.tag!=args.source and all(s!=args.tag for s in src.overrides.values())
 for j in src.fs:
  if (ROOT/'logs'/('grade'+args.tag+'.stop')).exists():break
  st=stage(j,src,args.tag,args.overwrite,args.ratio,args.dim,args.detail)
  if st==0:break
  if st>0:count+=1
 print('Processed %d frames in %.1f seconds'%(count,time.monotonic()-t0),flush=True)
if __name__=='__main__':
 p=ArgumentParser()
 p.add_argument('start',type=int,nargs='?',default=1)
 p.add_argument('end',type=int,nargs='?',default=1440)
 p.add_argument('--source',default='F')
 p.add_argument('--overrides',default='')
 p.add_argument('--tag',default='G')
 p.add_argument('--ratio',type=float,default=.578)
 p.add_argument('--detail',type=float,default=.591)
 p.add_argument('--dim',type=int,default=1536)
 p.add_argument('--overwrite',action='store_true')
 run(p.parse_args())
