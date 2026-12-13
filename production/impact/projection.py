import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import numpy as np, json
from boweye import path
def project(x,p):
 from frustum import projection
 y=projection(x,p)
 b=np.deg2rad(p[...,5]);u,v=np.cos(b),np.sin(b)
 X=(y[...,0]-.5)*3840.;Y=(y[...,1]-.5)*2160.
 return np.stack((1920+u*X-v*Y,1080+v*X+u*Y,y[...,2]),axis=-1)
if __name__=='__main__':
 f=int(sys.argv[1]) if len(sys.argv)>1 else 434
 p=path()[f-1];print(p)
 for file in Path('geometry/perf').glob('*_touch.npz'):
  d=np.load(file)
  if not 'p' in d or not 'names' in d or d['p'].shape[1]<f or d['p'].shape[2]<3:continue
  x=d['p'][:,f-1,2];y=project(x,p)
  for a,b,c in zip(d['names'],x,y):
   if 2060<c[0]<3950 and -75<c[1]<880 and 1<c[2]<20.:print(str(a),b.round(2),c.round(1))
