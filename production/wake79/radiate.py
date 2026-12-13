"""Secondary dispersive waves leaving the first few feet of the plunge.

Measure horizontal sections, not a radial source fixed at the end of the
slide. Give each expanding section an impulse and let the wake travel away
as the opening in the surface fills behind him.
"""
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy import ndimage as nd
from scipy.fft import rfft2,irfft2
import cv2
cv2.setNumThreads(1)
here=Path(__file__).resolve().parent
def fall(x,a,b):
 r=np.clip((x-a)/(b-a),0.,1.)
 return r*r*(3.-2.*r)
def crossing():
 d=np.load(here/'measure79.npz');times=d['f'];allp=d['p']
 rows=[]
 for idx in np.flatnonzero((times>725.62)&(times<741.5)):
  v=allp[idx].astype('d')-[11.735,72.65,0.]
  y,x,z=v.T;x=-x
  mask=abs(z)<.037
  if np.count_nonzero(mask)<6:continue
  p=np.column_stack([x[mask],y[mask]])
  a=np.zeros((419,1068),'u1')
  for pt in np.rint(p*206.+[208.,208.]).astype('i'):
   cv2.circle(a,tuple(pt),4,1,-1)
  a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(10,10)))
  n,cc,stat,cent=cv2.connectedComponentsWithStats(nd.binary_fill_holes(a).astype('u1'),8)
  prev=allp[idx-1,mask];nxt=allp[idx+1,mask]
  speed=48.*(prev-nxt);q=np.asarray(np.rint(p*206.+208.),'i')
  labs=cc[q[:,1],q[:,0]]
  for k in range(1,n):
   area=stat[k,-1]/206.**2
   if area<.00165:continue
   ids=labs==k
   if np.count_nonzero(ids)<4:continue
   vx,vz=np.median(speed[ids][:,[1,2]],axis=0)
   cx,cy=(cent[k]-208.)/206.
   w,h=np.std(p[ids],axis=0)
   rows.append([times[idx]-1,cx,cy,area,w,h,vz,vx])
 a=np.asarray(rows)
 t,x,y,A,wx,wy,vz,vx=a.T
 # Projected displaced volumes are normalised to the immersed body
 # fraction. Relieve most of each disturbance in its own short wake.
 swept=A*np.maximum(vz+.113*np.maximum(vx,0.),0.)/96.
 volume=.0704*swept/swept.sum()
 src=[]
 for i in range(len(t)):
  if volume[i]<.00014:continue
  w,h=np.sqrt([.078**2+wx[i]**2,.062**2+wy[i]**2])
  off=.032*vx[i]
  src.append((t[i],x[i]+.35*off,y[i],w,h,volume[i]))
  src.append((t[i]+2.97,x[i]+.63*off,y[i],w*1.23,h*1.16,-.77*volume[i]))
  src.append((t[i]+5.44,x[i]+.89*off,y[i],w*1.11,h*1.49,.217*volume[i]))
 return np.asarray(src),a
@lru_cache(2)
def forms():
 src,_=crossing()
 n=576;d=.0254
 x,y=np.meshgrid(np.arange(-n//2,n//2)*d,np.arange(-n//2,n//2)*d)
 qx=2.*np.pi*np.fft.rfftfreq(n,d);qy=2.*np.pi*np.fft.fftfreq(n,d)
 k=np.hypot(qx[None,:],qy[:,None])
 omega=np.sqrt((9.81*k+.073/1021*k**3)*np.tanh(k*2.74))
 package={}
 for t,a,b,wx,wy,vol in src:
  shape=np.exp(-.5*(((x-a)/wx)**2+((y-b)/wy)**2))
  shape*=vol/(np.sum(shape)*d*d)
  t=round(t*4.)*.25
  if t in package:package[t]+=shape
  else:package[t]=shape
 orders=sorted(package)
 signals=[(rfft2(package[t])*(1.-np.exp(-.5*(k*.648)**2))).astype('c8') for t in orders]
 return n,d,np.array(orders),np.stack(signals),np.float32(omega),np.float32(.41+.00072*k*k)
def field(frame):
 n,d,t,signals,w,q=forms()
 a=np.zeros(signals.shape[1:],'c8')
 for dt,h in zip((frame-t)/24.,signals):
  if dt>0.:
   a+=h*np.float32(fall(dt,0.,.042))*np.cos(w*np.float32(dt))*np.exp(-q*np.float32(dt))
 return irfft2(a)
def radiate(u,v,frame):
 n,d,*_=forms()
 q=field(frame)
 h=nd.map_coordinates(q,(n*.5+v/d,n*.5+u/d),order=1)
 h=.075*np.tanh(1.122*h/.075)
 wash=(fall(h,.022,.074)*.087+fall(abs(h),.011,.047)*.021)
 return np.float32(h),np.float32(wash)
if __name__=='__main__':
 s,a=crossing()
 xx,yy=np.meshgrid(np.arange(-2.,5.,.024),np.arange(-2.11,2.11,.024))
 print('Sections',len(a),'times',a[:,0].min(),a[:,0].max(),'wavelets',len(s),'bounds',s[:,1:3].min(0),s[:,1:3].max(0))
 for f in [725,726,728,730,732,735,739,744,750,766]:
  g=1000.*radiate(xx,yy,f-1)[0]
  y,x=np.unravel_index(g.argmax(),g.shape)
  print(f,'mm',np.round([g.min(),g.max()],1),'at',np.round([xx[y,x],yy[y,x]],2))
