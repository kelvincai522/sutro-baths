"""Advect entrained air through the three-dimensional carrier field."""
import json,zlib
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from jets import ease
class Air:
 def __init__(self,src):
  self.root=src
  meta=json.loads((src/'domain.json').read_text())
  self.x,self.y,_=meta['shape']
  self.offset=np.array([meta['x0'],meta['y0'],-meta['sw']*meta['dx']])
  self.res=meta['dx']
  self.rng=np.random.default_rng(581719)
  self.next=541171
  self.tracers=np.empty((0,11),'f')
  self.first=meta['start']+1;self.last=meta['end']+1
 def advect(self,f):
  d=self.tracers
  a=np.frombuffer(zlib.decompress((self.root/('%04d.v'%(f-1))).read_bytes()),'B').reshape(5,-1,self.y,self.x)
  flow=a[2:].view('i1')
  dt=1./24.
  p=d[:,:3];u=d[:,3:6]
  r,age,life,phase,ident=d[:,6:].T
  def sample(x):
   proj=(x-self.offset)/self.res-.5
   coords=proj.T[::-1]
   lookup=lambda h:map_coordinates(h,coords,order=1,output='f',mode='constant',cval=0.)
   return np.stack([lookup(h) for h in flow],axis=-1)/11.,lookup(a[0])/136.
  vel,density=sample(p+u*dt)
  # Buoyancy and a gentle, size-dependent oscillation around the local
  # up direction, damped in the fast part of the wake.
  rise=np.clip(.056+62.*r,.069,.258)
  freq=np.clip(.046/r,17.,43.)
  sideways=rise*np.clip(.21+.13*np.sin(phase),.08,.36)/(1.+np.linalg.norm(vel,axis=1)*.64)
  vel[:,0]+=sideways*np.sin(phase+freq*age)
  vel[:,1]+=sideways*np.cos(1.173*phase+.879*freq*age)
  vel[:,2]+=rise
  drag=np.clip(22.-1314.*r,10.,23.)
  blend=(1.-np.exp(-dt*drag))*(.2+.8*ease(density,.0,.38))
  endvel=u+blend[:,None]*(vel-u)
  p+=.5*dt*(endvel+u)
  u[:]=endvel
  age+=dt
  keep=(age<life)&(p[:,2]<.05)&(p[:,2]>-1.538)
  self.tracers=d[keep]
 def emit(self,raw,f):
  rng=self.rng
  if len(self.tracers):
   self.advect(f)
  # The FLIP spawn table is an importance sample of the moving foam.
  # Renew a fraction each exposure and keep each accepted pocket for
  # its own lifetime. Never substitute an unrelated new random cloud.
  target=min(15100,int(len(raw)*1.929))
  if len(raw) and target:
   room=max(0,int(target-len(self.tracers)))
   activity=np.linalg.norm(raw[:,3:6],axis=1)
   prob=np.maximum(.08,.36+1.69*ease(activity,.27,3.2))*np.clip(raw[:,7],.1,1.)
   m=min(len(raw),int(target*.174+room*.191),room)
   if m>0:
    j=rng.choice(len(raw),m,replace=False,p=prob/prob.sum())
    r=(.00159*(raw[j,6]/.0039)**.628)*np.clip(rng.gamma(6.,.16667,m),.47,1.86)
    r=np.clip(r,.000264,.00494)
    # Larger air pockets rise out or burst more quickly.
    life=np.clip(.298+.064*rng.gamma(1.63,.982,m)-17.28*r+.141*raw[j,7],.198,.7)
    v=raw[j,3:6].copy()
    v[:,2]+=np.clip(.05+28.*r,.06,.21)
    p=raw[j,:3]
    phase=rng.uniform(-np.pi,np.pi,m)
    ident=self.next+np.arange(m)
    start=np.c_[p,v,r,np.full(m,.0),life,phase,ident]
    self.tracers=np.concatenate((self.tracers,np.float32(start)))
    self.next+=m
  if not len(self.tracers):return np.empty((0,10),'f')
  d=self.tracers
  nr=len(d)
  r,age,life,phase,ident=d[:,6:].T
  age_factor=(.282+.718*ease(age,.0,.074))*ease(life-age,.0,.093)
  fade=ease(d[:,2],.018,-.037)*ease(self.last-f,0.,10.)
  radii=r*age_factor*fade
  rows=np.c_[d[:,:6],radii,np.full(nr,-1.),ident,np.full(nr,-1.)]
  return np.float32(rows[radii>.0001])
