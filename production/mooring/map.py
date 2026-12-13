from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from boweye import path
from scipy.spatial.transform import Rotation
def project(world,q):
 r,t,a=q[:,3:6].T
 R=Rotation.from_euler('ZXZ',np.column_stack([-r,t+90.,a]),degrees=True).as_matrix()
 p=(world-q[:,:3][:,None,:])@R
 dd=p[:,:,2:]
 img=[1920.,1080.]+[-1.,1.]*(p[:,:,:2]/dd)*((3840./36.)*q[:,6,None,None])
 inside=(dd[:,:,0]<-.2)&np.all((img>=[-90,-75])&(img<[3930,2235]),axis=-1)
 return np.dstack([img,-dd,inside.astype('f')])
if __name__=='__main__':
 q=path()
 for x in (4.67,18.66):
  a=project(np.array([[x,81.14,h] for h in (5.38,4.65,3.9,.6)]),q)
  pps=np.maximum(.001,q[:,6]*3840/36)/a[:,1,2]
  for mm in [0,64,96,142,195]:
   b=(a[:,:3,3].max(1)>0)&(pps>mm)
   print('Ladder',x,mm,[(i+1,j) for i,j in np.flatnonzero(np.diff(np.r_[0,b,0])).reshape(-1,2)])
  for f in (389,525,545,597,652,674,699,728,749,765,775,785,799,828,866,883,948):
   if np.any(a[f-1,:,3]):print(f,round(pps[f-1]),np.rint(a[f-1,1,:2]).astype(int))
