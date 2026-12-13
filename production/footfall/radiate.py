"""Outward running surface waves excited by the measured surface crossing.
The nonlinear crown stays in the particle solve. This low-frequency mode is
free to propagate past the region affected by the short FLIP boundary.
"""
from pathlib import Path
import sys,os,math
from functools import lru_cache
import numpy as np
from scipy import ndimage as nd
from scipy.fft import rfft2,irfft2
import cv2
cv2.setNumThreads(1)
here=Path(__file__).resolve().parent
def fall(x,a,b):
 t=np.clip((x-a)/(b-a),0.,1.)
 return t*t*(3.-2.*t)
def crossing():
 # A horizontal section of the clothed outer envelope. At contact the
 # hands merge and then separate, followed by the head, torso and legs.
 d=np.load(here/'measure444.npz')
 fs=d['f'];allp=d['p']
 times=np.flatnonzero((fs>841.51)&(fs<=846.5))
 samples=[]
 for index in times:
  v=allp[index].astype('d')-[20.245,74.05,0.]
  x=np.column_stack([-v[:,1],v[:,0],v[:,2]])
  z=x[:,2]
  # A small slab gives a conservative estimate of the section even
  # where a fabric boundary is open at cuffs, collar and trouser legs.
  points=x[abs(z)<.042]
  if len(points)<6:continue
  a=np.zeros((331,478),'u1')
  for q in np.rint(210.*points[:,:2]+[256.,166.]).astype('i'):
   cv2.circle(a,tuple(q),3,1,-1)
  a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(12,12)))
  a=nd.binary_fill_holes(a);y,x=np.nonzero(a)
  if len(x)<100:continue
  area=len(x)/(210.*210.)
  vel=np.median((allp[index-1,abs(z)<.042,2]-allp[index+1,abs(z)<.042,2])*48.)
  cx,cy=(x.mean()-256.)/210.,(y.mean()-166.)/210.
  w,h=x.std()/210.,y.std()/210.
  samples.append([fs[index]-1,cx,cy,area,w,h,vel])
 rows=np.asarray(samples)
 q=np.maximum(0.,rows[:,3]*rows[:,6])/96.
 # Normalise to a plausible net displacement, preserving measured
 # timing and scale of the opening of the surface under the diver.
 mass=q/q.sum()*.0759
 base=np.average(rows[:,1:3],0,weights=q)
 sx=np.sqrt(.072**2+rows[:,4]**2)
 sy=np.sqrt(.071**2+rows[:,5]**2)
 src=np.column_stack((rows[:,:3],sx,sy,mass))
 peak=rows[np.argmax(q),0]
 # Cavity inflow and recoil as the legs disappear. Their speeds and
 # directions are local to the closing pocket at the surface.
 x,y=base
 cavity=[[peak+2.18,x-.032,y+.015,.176,.204,-.0398],
         [peak+3.41,x+.031,y-.012,.093,.106,-.0182],
         [peak+5.02,x+.035,y-.018,.108,.089,.0124],
         [peak+6.36,x+.068,y-.008,.145,.132,.0068]]
 return np.vstack((src,cavity)),rows
@lru_cache(2)
def forms():
 src,_=crossing()
 # Finite-depth capillary-gravity dispersion. Allow a large guard
 # interval around the patch so periodic images cannot re-enter it.
 n=512;d=.0228
 x,y=np.meshgrid(np.arange(-n//2,n//2)*d,np.arange(-n//2,n//2)*d)
 qx=2.*np.pi*np.fft.rfftfreq(n,d)
 qy=2.*np.pi*np.fft.fftfreq(n,d)
 k=np.hypot(qx[None,:],qy[:,None])
 omega=np.sqrt((9.81*k+.073/1021*k**3)*np.tanh(k*2.74))
 f=[];kernels=[]
 for t,a,b,wx,wy,vol in src:
  design=np.exp(-.5*(((x-a)/wx)**2+((y-b)/wy)**2))
  design*=vol/(np.sum(design)*d*d)
  co=rfft2(design)*(1.-np.exp(-.5*(k*.527)**2))
  f.append(t);kernels.append(co.astype('c8'))
 return n,d,np.array(f),np.stack(kernels),np.float32(omega),np.float32(.31+.00091*k*k)
def field(frame):
 n,d,t,signals,w,q=forms()
 a=np.zeros(signals.shape[1:],'c8')
 for dt,h in zip((frame-t)/24.,signals):
  if dt>0:
   a+=h*np.float32(fall(dt,0.,.032))*np.cos(w*np.float32(dt))*np.exp(-q*np.float32(dt))
 return irfft2(a)
def radiate(u,v,frame):
 n,d,*_=forms()
 mag=np.hypot(u+.043,v)
 f=field(frame)
 h=nd.map_coordinates(f,(n*.5+v/d,n*.5+u/d),order=1)
 # A slight directional difference across the flow comes from the
 # bathers' existing swell. Keep the new slope continuous at the edge.
 h*=fall(mag,.139,.369)
 h=.087*np.tanh(1.32*h/.087)
 wash=(fall(h,.021,.071)*.13+fall(abs(h),.013,.047)*.032)
 return np.float32(h),np.float32(wash)
if __name__=='__main__':
 a,b=crossing()
 print('Measured cross section',len(b),b[0],b[-1],'peak',b[b[:,3].argmax()])
 xx,yy=np.meshgrid(np.arange(-2.,3.,.022),np.arange(-1.86,1.86,.022))
 for f in [841,842,843,844,845,846,848,851,854,858,862,866,873,882]:
  h,w=radiate(xx,yy,f-1)
  r=np.hypot(xx,yy)
  print(f,'cm at 0.5,1,1.5m',np.round([np.max(abs(h[r>a]))*100. for a in [.5,1.,1.5]],2),'height',np.round([100.*h.min(),100.*h.max()],2))
