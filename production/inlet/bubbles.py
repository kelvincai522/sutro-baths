"""Entrain air on the moving swimsuit and limbs as they enter the water.

The large cavities are resolved in the grid. Where the air film between
a submerged leg and the liquid is thinner than a cell, cluster the tiny
pockets at the actual passing triangles. The bubbles enter the same flow
as the surrounding fluid, including the spatially varying upward slip.
"""
from pathlib import Path
import numpy as np
from whitecaps import Air,ease
here=Path(__file__).resolve().parent
class Foam(Air):
 def __init__(self,src,name,c):
  super().__init__(src)
  geom=np.load(here/(name+'.npz'))
  self.tag=name
  ranks=geom['bodyM']
  mask=np.isin(ranks,[0,5,6,7])
  self.faces=geom['bodyT'][mask].astype(int)
  self.type=ranks[mask]
  h=np.load(here/(name+'_solid.npz'))
  self.t=h['f']
  origin=np.array([*c['origin'],0.])
  co,si=np.cos(c['angle']),np.sin(c['angle'])
  self.R=np.array([[co,-si,0.],[si,co,0.],[0.,0.,1.]])
  self.shapes=np.float32((h['p']-origin)@self.R)
  self.speeds=np.gradient(self.shapes,axis=0)*96.
  self.y0=np.zeros((0,11),'f')
  self.n=np.random.default_rng(298471 if self.tag=='cove' else 75637)
  self.run=0
 def links(self,f):
  n=self.n
  w=int(np.argmin(abs(self.t-f)))
  if w<4 or f<self.first+1 or f>self.last-6:return
  t=self.faces
  x=self.shapes[w,t]
  y=self.shapes[w-4,t]
  mid=x.mean(1)
  last=y.mean(1)
  speed=24.*(last[:,2]-mid[:,2])
  k=np.where((mid[:,2]<.002)&(last[:,2]>=.002)&(speed>.31))[0]
  if not len(k):return
  u=(last[k,2]-.002)/(last[k,2]-mid[k,2])
  y1=(1-u[:,None,None])*y[k]+u[:,None,None]*x[k]
  e=y1[:,1]-y1[:,0];g=y1[:,2]-y1[:,0]
  d=np.cross(e,g)
  length=np.linalg.norm(d,axis=1)
  norm=d/np.maximum(1.e-10,length[:,None])
  area=.5*length
  fraction=np.clip(.414+.142*speed[k],.15,1.26)
  # Most air follows exposed edges. The wool carries a different load
  # from smooth skin, along with a slower companion trail behind the toe.
  emission=area*fraction*(.315+.818*np.abs(norm[:,2])+.33*(self.type[k]==6))
  if emission.sum()<1.e-7:return
  seeds=min(len(k),2048,int(emission.sum()*3800.+n.random()))
  if not seeds:return
  ix=n.choice(len(k),seeds,p=emission/emission.sum(),replace=True)
  count=np.clip(n.poisson(2.18,seeds)+1,1,8)
  ii=np.repeat(ix,count)
  jj=k[ii];m=len(ii)
  uv=np.repeat(n.dirichlet([1.3,1.3,1.3],size=seeds),count,axis=0)
  uv=np.maximum(.043,uv+n.normal(0,.07,(m,3)));uv/=uv.sum(axis=1,keepdims=True)
  depth=n.exponential(.017,m)+.003
  a=np.einsum('ij,ijk->ik',uv,x[jj])
  b=np.einsum('ij,ijk->ik',uv,self.speeds[w,t[jj]])
  z=n.gamma(2.,.0048,m)
  r=np.clip(n.lognormal(-6.04,.53,m),.00053,.0073)
  velocity=norm[ii]*n.uniform(.077,.631,(m,1))
  drag=.22+.445*np.clip(norm[ii,2],-.2,1.)
  velocity+=b*drag[:,None]
  v=n.normal(0.,.008,(m,3))
  t1=((1.-u[ii])/24.)[:,None]
  a+=norm[ii]*depth[:,None]+(velocity-b)*t1+v
  a[:,2]=np.minimum(-z-.008,a[:,2])
  velocity[:,2]+=np.clip(48.*r,.042,.338)
  life=np.clip(n.gamma(8.1,.063,m),.189,.86)
  id=self.next+np.arange(m)
  self.next+=m
  self.run+=m
  a0=np.c_[a,velocity,r,np.maximum(.026,t1[:,0]),life,n.uniform(-np.pi,np.pi,m),id].astype('f')
  self.tracers=np.concatenate([self.tracers,a0])
 def advect(self,f):
  super().advect(f)
  self.links(f)
 def emit(self,raw,f):
  if not len(self.tracers):
   self.links(f)
   if len(self.tracers):
    # Start with the measured time of the first crossing, before
    # advecting the newly released air through the carrier field.
    first=self.tracers;self.tracers=np.empty((0,11),'f')
    other=super().emit(raw,f)
    self.tracers=np.concatenate((self.tracers,first))
    x=np.c_[first[:,:6],first[:,6]*.536,np.full(len(first),-1.),first[:,10],np.full(len(first),-1.)]
    return np.concatenate((other,np.float32(x)))
  return super().emit(raw,f)
