from sealook import *
from pathlib import Path
import json,sys
def proof(path):
 conf=json.loads(path.read_text())
 f=conf['frame']
 q=read(path.with_suffix('.exr'))
 x,y=conf['x1'],conf['y1']
 h,w=q.shape[:2]
 target=ROOT/'previews'/'mariner'
 test=path.parent.name
 dest=target/(path.stem+test+'.jpg')
 if dest.exists():return
 if f==556 and path.stem.endswith('-0'):ref=ROOT/'frames'/'prints'/'0556.exr'
 elif f==559 and path.stem.endswith('-1'):ref=ROOT/'frames'/'speed'/'0559.exr'
 else:ref=None
 if ref:
  t=read(ref)
  # Data window is defined relative to Blender's bottom-left corner.
  y=conf['y2']-h
  x1,y1=x,y
  best=[.5]
  for dx in range(-2,3):
   for dy in range(-2,3):
    err=np.mean(abs(t[y+dy:y+dy+h:4,x+dx:x+dx+w:4]-q[::4,::4]))
    if err<best[0]:best=[err,x+dx,y+dy]
  x,y=best[1:];print('shift',path.stem,x-x1,y-y1,best[0],flush=True)
  source=target/(path.stem+'Ref.jpg')
  if not source.exists():write(source,process(t,f,'F')[y:y+h,x:x+w],q=99)
 else:
  t=np.zeros((2160,3840,3),dtype='f')
  x=min(x,t.shape[1]-w);y=min(y,t.shape[0]-h)
  t[:]=np.median(q[::13,::13],axis=(0,1))
 t[y:y+h,x:x+w]=q
 result=process(t,f,'F')
 write(dest,result[y:y+h,x:x+w],q=99)
 print('Wrote',dest.name,flush=True)
if __name__=='__main__':
 for v in sys.argv[1:]:
  for path in sorted((ROOT/'frames'/'screen-tests'/v).glob('*.json')):proof(path)
