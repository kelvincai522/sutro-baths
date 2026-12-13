"""Starting and stopping with a fluid head, second board unmasked."""
import numpy as np
from scipy.interpolate import CubicSpline
from frustum import projection
def sstep(t,lo,hi):
 a=np.clip((t-lo)/(hi-lo),0.,1.)
 return a*a*a*(a*(6*a-15)+10.)
def adapt(base):
 t=np.arange(1441,dtype=float)/24.
 # A gentle lift at the start, then let the move settle over the centre of the hall.
 T=2.39;u=np.maximum((t-(60.-T))/T,0.)
 pt=t-.59*t*np.maximum(1.-t/3.87,0.)**3.-T*.957*(u**3-.5*u**4)
 path=CubicSpline(t,base)(pt)
 bump=np.sin(np.pi*np.clip((pt-.52)/12.06,0.,1.))**2
 steer=sstep(pt,2.01,6.647)*(1.-sstep(pt,6.87,11.87))
 path[:,0]-=2.38*bump
 path[:,3]-=1.656*steer
 path[:,4]-=2.71*steer
 path[:,2]-=.192*steer
 path[:,7]-=3.12*steer
 # Transition into a wider field of view as the camera rises above the toboggans.
 finish=sstep(pt,54.385,59.25)
 path[:,2]+=.422*finish
 path[:,4]-=.773*finish
 path[:,3]+=1.772*finish
 path[:,6]-=.611*finish
 path[:,7]+=1.39*finish
 # Lift the eye to the open window through the refractive surface.
 look=sstep(pt,18.931,20.276)*(1.-sstep(pt,20.276,21.783))
 path[:,4]+=6.32*look
 path[:,6]-=.223*look
 return path
def report(b):
 v=np.gradient(b,axis=0)*24.
 speed=np.linalg.norm(v[:,:3],axis=-1)
 accel=np.gradient(v,axis=0)*24.
 print('min,max and mean velocity',speed.min(),speed.max(),speed.mean())
 print('moved',np.round(np.linalg.norm(np.diff(b[:,:3],axis=0),axis=1).sum(),2))
 print('max a',np.max(np.linalg.norm(accel[:,:3],axis=1)),'angular v',np.max(abs(v[:,3:6]),axis=0))
 print('end',b[-1].round(2))
 print('first 14s velocity',np.round(speed[:337:12],2))
 print('last 5s velocity',speed[-121::12].round(2))
 for n,pos in enumerate([(23.4,7),(23.4,14),(23.4,21),(23.4,28),(23.4,35)]):
  dist=np.linalg.norm(b[:,:2]-pos,axis=1)
  print(pos,'min',dist.min().round(3),'at',(dist.argmin()/24.).round(2))
 p=np.load('geometry/perf/action_touch.npz')['p'][1]
 aim=projection(p[:,1],b)
 post=projection(np.array([23.4,21,3]),b)
 for i in np.arange(145,199,6):
  print('%d  %.2fs'%(i+1,i/24.),aim[i,:2].round(3),'clearance',round(960*(post[i,0]-aim[i,0])))
if __name__=='__main__':
 v=adapt(np.load('geometry/sub3.npy'))
 np.save('geometry/sub5.npy',np.float32(v))
 report(v)
