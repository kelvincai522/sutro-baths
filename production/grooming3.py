"""Grooming for the upper gallery. Brush, shoulders and eyelids all
share a bind pose and skinning weights with the principal actor."""
from pathlib import Path
from scipy.interpolate import CubicSpline
from math import pi
import numpy as np
from tailoring import unit,mat_v

def bundle(a,path,radius,colors,weights=None,sides=3):
 p=np.array(path)
 m,l,d=p.shape
 dir=unit(np.gradient(p,axis=1))
 u=unit(np.cross(dir,[0.,0.,1.]))
 v=np.cross(dir,u)
 theta=np.arange(sides)*2.*np.pi/sides
 points=p[:,:,None,:]+radius[:,:,None,None]*(u[:,:,None,:]*np.cos(theta)[None,None,:,None]+v[:,:,None,:]*np.sin(theta)[None,None,:,None])
 i=np.arange(sides*(l-1))
 j=np.where(i%sides==sides-1,i+1-sides,i+1)
 ff=np.stack((i,j,j+sides,i+sides),axis=1)
 outer=np.broadcast_to(ff,(m,len(ff),4))+np.arange(m)[:,None,None]*(sides*l)
 ids=[a.idx(str(k)) for k in colors]
 wt='Head' if weights is None else np.repeat(weights,l*sides,axis=0)
 a.add(points.reshape(-1,3),outer.reshape(-1,4),wt,np.repeat(ids,len(ff)))
def eye(a):
 rng=a.rng;r=rng.uniform
 W=a.src['w']/255.
 for side in [-1,1]:
  k0=[5269,5266,5213,5212,5218,5221,5225]
  k0=np.asarray(k0)+np.nonzero((W[:,21]>.43)&(a.body[:,0]>0.))[0][0]-5212
  v=a.body[k0].copy();v[:,0]*=side
  ix=np.array([np.linalg.norm((a.body-x),axis=1).argmin() for x in v])
  p=a.body[ix]
  w=W[ix];assert np.min(w[:,21])>.47,(a.idx0,ix,w[:,21])
  assert np.sum(np.diff(abs(p[:,0]))<0)==0
  off=np.linalg.norm(np.diff(p,axis=0),axis=1)
  t=np.r_[0.,np.cumsum(off)/sum(off)]
  length=.00643 if a.female else .00563
  n=77 if a.female else 63
  x=np.linspace(.004,.996,n)+r(-.004,.004,n)
  waist=CubicSpline(t,p,bc_type='natural')(x)
  weights=np.stack([np.interp(x,t,q) for q in w.T],axis=1)
  fromroot=r(-.00073,-.00038,n)
  waist+=np.stack((r(-.00012,.00012,n),fromroot,r(.00045,.00148,n)),axis=1)
  wide=np.sin(x*pi)*.284+.682*x+.183
  end=length*r(.64,1.23,n)*wide
  outer=r(.031,.36,n)+.46*(2.*x-1.)
  toward=r(-1.08,-.832,n)+.397*x
  high=r(.217,.534,n)+(.137 if a.female else .046)
  dst=waist+end[:,None]*np.stack([outer*side,toward,high],axis=1)
  t=np.linspace(0.,1.,6)[None,:,None]
  path=waist[:,None,:]*(1.-t)+dst[:,None,:]*t
  path[:,:,2]-=end[:,None]*.203*np.sin(pi*t[:,:,0])
  rr=r(.083,.171,(n,1))*.001*(1.-.903*t[:,:,0]**1.43)
  bundle(a,path,rr,rng.choice(['umberhair','browhair'],n,p=[.22,.78]),weights)
  z=a.view('brow')
  z=z[z[:,0]*side>.006]
  n=123
  u=np.linspace(.023,.948,n);x=(.011+.042*u+r(-.00085,.00085,n))*side
  ix=np.argsort(abs(z[None,:,0]-x[:,None]))[:,:6]
  near=z[ix]
  y=np.min(near[...,1],axis=1)
  h=np.mean(near[...,2],axis=1)
  start=np.stack([x,y-.00004,h+r(-.0028,.0017,n)],axis=1)
  dx=r(.0016,.0049,n)
  br=dx*(.242+.714*u)
  high=r(.00132,.00378,n)-.0029*u
  reach=start+np.stack([side*dx,br,high],axis=1)
  path=start[:,None,:]*(1.-t)+reach[:,None,:]*t+np.sin(pi*t)*np.array([0.,-.00098,.00076])
  rr=r(.065,.147,(n,1))*.001*(1.-.94*t[:,:,0]**1.21)
  bundle(a,path,rr,rng.choice(['umberhair','browhair','sunhair'],n,p=[.454,.444,.102]))
def brush(a):
 # The front of the chin and the end of the philtrum vary with the actual shape
 # of the face. Lay each side in two passes, finishing with finer flyaways.
 rng=a.rng;r=rng.uniform;g=rng.normal
 z=a.view('mouth')[:,2].mean()
 for side in [-1,1]:
  n=693;steps=11
  t=np.linspace(0.,1.,steps)[None,:]
  x0=r(.06,26.4,n)[:,None]
  tone=r(0,1,(n,1))
  # A small upward turn to the tips.
  xend=1.554*x0+4.*(x0/21.)**.673+g(0.,1.939,(n,1))+1.41
  xend-=np.maximum(0.,xend-40)*.411
  x=x0*(1.-t)+xend*t+1.434*np.sin(pi*t)*np.clip(x0/23.,.15,1.06)
  s0=17.312-.203*x0+1.61*np.sin(x0*.222)-tone*4.243+g(0.,1.47,(n,1))
  s1=8.4-.254*xend-6.447*tone+.123*np.maximum(0.,xend-26.31)**1.539+g(0.,1.025,(n,1))
  h=s0*(1.-t)+s1*t+np.sin(pi*t)*g(.717,1.0,(n,1))
  # The hair curves away from the skin then sweeps back at the cheeks.
  dep=np.interp(x,[0,6,12,16,21,27,31,41,49],[-155.3,-155.4,-154.3,-152.,-149.,-145.1,-141.4,-134.3,-126.6])
  dep+=g(1.18,1.14,(n,1))-5.1*np.sin(.804*pi*t)-7.05*t
  dep+=1.91*tone+1.443*(x/43.)**2
  h+=.263*np.sin(6.43*t+r(0.,pi,(n,1)))
  path=.001*np.stack([x*side,dep,h],axis=2)+np.array([0.,0.,z])
  rr=r(.136,.331,(n,1))*.001*(1.-.957*t**2.417)
  bundle(a,path,rr,rng.choice(['umberhair','browhair','sunhair','warmhair'],n,p=[.42,.226,.206,.148]))
