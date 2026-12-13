"""A soft follow through the head turn. The dolly path and zoom are untouched."""
from pathlib import Path
import numpy as np
G=Path(__file__).resolve().parent/'geometry'
def accent(f,r,c,s):
 # Gaussian with a C² window to leave precisely zero influence outside the shot.
 b=np.abs((f-c)/r)
 t=np.maximum(0.,np.minimum(1.,(1.-b)*4.2))
 return np.exp(-.5*((f-c)/s)**2)*t*t*t*(t*(6.*t-15.)+10.)
def follow(v,weight=1):
 f=np.arange(len(v))+1.
 a=v.copy()
 a[:,3]+=2.6*weight*accent(f,37.,565.9,11.81)
 a[:,4]-=3.76*weight*accent(f,35.,565.88,10.06)
 a[:,7]-=.534*weight*accent(f,27.,561.4,7.06)
 return a
if __name__=='__main__':
 base=np.load(G/'sub7.npy')
 a=follow(base)
 np.save(G/'sub8.npy',a)
 for t in [base,a]:
  speed=np.gradient(t[:,3:5],axis=0)*24.
  acc=np.gradient(speed,axis=0)*24.
  print('clockwise speed and tilt, deg/s / peak acceleration')
  print(np.c_[speed[526:601].min(0),speed[526:601].max(0),abs(acc[526:601]).max(0)].round(2))
 print(a[[554,555,558],3:])
