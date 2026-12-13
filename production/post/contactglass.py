from filmwater import *
from sealook import *
from pathlib import Path
import json
def cleanup_one(a,f,d,weight,tag,p=None):
 start=time.monotonic()
 if p is None:p=plate()
 q=p.optics(a,f,mt=7,lenses=47,gain=d,weight=weight,debug=False) if d>0 else a
 g=process(q,f,'F')
 folder=ROOT/'previews'/'portlook'
 write(folder/('%04d%s.jpg'%(f,tag)),g,98)
 return g
def tests(fs,src):
 p=plate()
 b=Plate()
 b.shards=[shard for i,shard in enumerate(b.shards) if (i<9 or (i%3==0 and abs(shard[1])>60.))]
 b.shards=[(e[0],e[1],e[2],e[3]*(.833 if i<9 else .941),*e[4:]) for i,e in enumerate(b.shards)]
 for f in fs:
  file=ROOT/'frames'/src/('%04d.exr'%f)
  if not file.is_file():continue
  a=read(file)
  v=cleanup_one(a,f,0.,0.,'A',p);vy=luma(v)
  for tag,prm,sl,weight in [('C',b,.53,.798),('P',p,.575,.88)]:
   res=cleanup_one(a,f,sl,weight,tag,prm)
   t=luma(res)
   h,w=t.shape
   diff=np.abs(vy-t)*255.
   print(f,tag,'median peak',np.percentile(diff,[50,99,99.8,100]).round(2),'abs',round(float(diff.mean()),4),'mean center',round(float(diff[h*2//5:h*3//4,w//3:w*2//3].mean()),4),flush=True)
if __name__=='__main__':
 tests([int(v) for v in sys.argv[2:]],sys.argv[1])
