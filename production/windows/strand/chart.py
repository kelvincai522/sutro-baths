from pathlib import Path
import numpy as np
import sys
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base))
from projected import camera,camvec
A=base/'ground'/'reef'/'sheet'
G=base/'ground'/'model'
p=np.load(A/'grid.npz')
x,y=p['x'],p['y']
B=np.load(G/'beach-datum.npy')
def water(i):return np.load(A/('sea%+04d.npy'%i),mmap_mode='r')
if __name__=='__main__':
 for p in (np.load(G/'coast.npz'),np.load(G/'point_lobos.npz')):
  print([(k,p[k].shape) for k in p])
 print(len(x),len(y),x[0],x[-1],y[0],y[-1],B.shape)
 ix=(x>-50)&(x<-24)
 for yy in np.arange(-59,-25,2):
  j=np.searchsorted(y,yy)
  shore=np.flatnonzero(ix&(B[j]>.5)&(B[j]<1.33))
  if not len(shore):continue
  z=B[j,ix];xx=x[ix]
  h=[]
  for f in range(1,145,12):
   c=water(f)[j,ix,0]
   wet=np.where((c>z)&(z>-4.))[0]
   h.append(float(xx[wet[-1]]) if wet.size else np.nan)
  proj=camera(camvec(103,1280),np.array([[np.nanmean(h),yy,1.],[np.nanmean(h)+1.,yy,1.]]))
  print(yy,'edge/1m',proj[0].astype(int),(proj[1]-proj[0]).round(1),np.round([z.min(),z.max()],2),'cx',np.around(h,2))
