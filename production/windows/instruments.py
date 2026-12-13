"""Record the distribution of breaking events in the same wave packets that drive the spray."""
from projected import *
from pathlib import Path
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
destination=Path(__file__).parent.parent/'sound'/'surf'
sheet=Path(__file__).parent/'ground'/'reef'/'sheet'
def measure():
 times=np.arange(-32,291)
 data=np.zeros((len(times),6,8))
 for k,f in enumerate(times):
  bits=np.load(sheet/('seed%+04d.npy'%f))
  i,j,x,y,eta,h,u,v,rise,speed,c,em,gx,gy=bits.T
  cam=camvec(f)
  yaw=np.deg2rad(cam[3])
  dx=x-cam[0];dy=y-cam[1]
  d=np.sqrt(dx**2+dy**2+(cam[2]-eta)**2)
  power=em**1.538*(.427+np.minimum(2.7,np.maximum(0,rise)*.145))*(1.+.132*speed)*(.344+.602*np.clip(c/2.72,0,1)+.491*np.clip((eta-1.27)/2.1,0,1))
  level=power*((32./(12.+d))**1.82)
  right=(dx*np.cos(yaw)-dy*np.sin(yaw))/d
  forward=(dx*np.sin(yaw)+dy*np.cos(yaw))/d
  # 0 outside. 1 shore under camera. 2 far reef.
  # 3 wall of baths. 4 causeway. 5 north tip of intake.
  zone=np.ones_like(i,dtype='i')
  zone[(x<-59.)|(y<-87.)]=0
  zone[(x<-57.)&(y>-26.)]=2
  zone[(x>=-57.)&(y>-27.)]=3
  zone[(x>=-67.71)&(x<-18.73)&(y>-39.)&(y<-8.)]=4
  zone[(y>58.)]=5
  for z in range(6):
   idx=zone==z
   energy=level[idx]
   e=energy.sum(dtype='d')
   if e>0:
    data[k,z]=[e]+[(a[idx]*energy).sum(dtype='d')/e for a in (d,right,forward,x,y,eta,speed)]
 np.savez(destination/'spindrift.npz',time=(times-1.)/24.,data=data)
def report():
 o=np.load(destination/'spindrift.npz');time=o['time'];a=o['data']
 for k in range(6):
  smooth=gaussian_filter1d(a[:,k,0],2.26)
  imax=np.argmax(smooth)
  rises=find_peaks(smooth,distance=15,prominence=smooth[imax]*.145)[0]
  p=a[imax,k,:]
  print(k,'max',np.round(p,2),'at %.2fs'%time[imax],[(round(float(time[i]),2),int(smooth[i]),round(float(a[i,k,2]),2)) for i in rises])
if __name__=='__main__':measure();report()
