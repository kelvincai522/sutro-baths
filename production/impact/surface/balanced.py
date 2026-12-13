"""Offline FLIP re-simulation of the first diver in the final performance.

Probe mode evaluates the collision field only. Normal mode integrates the
incompressible solve, particle motion, foam and air on every substep.
"""
from pathlib import Path
import numpy as np
import ctypes as ct
import json,os,sys
from scipy.interpolate import CubicSpline
from scipy import ndimage
from PIL import Image
HERE=Path(__file__).resolve().parents[1]
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
import hydro as H
from hydro import ensure,V,F,I
ACT=ROOT/'cypress'
G=ct.CDLL(str(HERE/'surface'/'guarded.so'))
for name in ('step','create','extract','trim'):
 getattr(G,name).argtypes=getattr(H.sim,name).argtypes
G.faces.argtypes=[I,I,V];G.pose.argtypes=[V,V,V];G.readContact.argtypes=[V,I,I]
original=H.prepare
H.sim=G
def point(p):
 return np.ascontiguousarray((p-np.array([15.25,42.716,0.],dtype='d'))*np.array([-1.,-1.,1.],dtype='d'),np.float32)
def upload(p,u):
 p=np.ascontiguousarray(p,'f');u=np.ascontiguousarray(u,'f')
 box=np.r_[p.min(axis=0),p.max(axis=0)].astype('f')
 assert np.isfinite(box).all() and np.isfinite(u).all()
 ensure(G.pose(p.ctypes.data,u.ctypes.data,box.ctypes.data))
def topology():
 d=np.load(ACT/'source.npz')
 f=d['bodyT'];typ=d['bodyM']
 # Skin, hair, cloth. Omit the embedded eye shells, teeth and trim
 # overlays, which have no bearing on the outer displacement volume.
 t=np.ascontiguousarray(f[np.isin(typ,[0,5,6,7])],'i')
 nv=len(d['bodyV'])
 assert nv==19455 and np.min(t)>=0 and np.max(t)<nv
 ensure(G.faces(nv,len(t),t.ctypes.data))
 return nv
class Body:
 def __init__(self,q):
  self.s=float(q['s'].item());self.p=q['joints'];self.Q=q['rot']
  self.B=q['sk'][:,1]-q['sk'][:,0]
  assert .73<self.s<1.21
 def point(self,k,ofs=(0.,0.,0.)):
  return self.p[:,k]+self.Q[:,k]@np.asarray(ofs)
class Skin:
 def __init__(self):
  d=np.load(ACT/'solid.npz')
  q=np.load(ACT/'caps.npz')
  self.f=d['f']
  assert np.max(np.abs(self.f-q['f']))<.00001
  assert self.f[0]<=413. and self.f[-1]>=473. and np.max(np.abs(np.diff(self.f)-.25))<1e-5
  self.p=point(d['p'])
  assert self.p.shape[1:]==(19455,3)
  self.n=len(self.f)
  b=Body(q)
  c=H.body_proxy(b,(15.25,42.716),np.pi)
  # The contact skin extends to the fingertips. Keep capsule fallback
  # slightly inside its surface, for the deep core only.
  c[...,3]*=.884
  self.proxy=CubicSpline((self.f-1.)/24.,c)
  self.first=True
  t,v=original('dive')
  dt=(self.f-1.)/24.
  e=np.linalg.norm(self.proxy(dt)[:,:,:,:3]-t(dt)[:,:,:,:3],axis=-1)
  print('Capsule delta pre-stroke (m) median and max',np.quantile(e[self.f<427],[.5,1]),'later',np.quantile(e[self.f>=427],[.5,1]),flush=True)
  self.u=np.ascontiguousarray(np.gradient(self.p,1./96.,axis=0),'f')
  print('Solid samples',self.p.shape,'max speed',np.max(np.linalg.norm(self.u,axis=2)),'m/s',flush=True)
 def mesh(self,t):
  z=(t*24.+1.-self.f[0])*4
  i=min(self.n-2,max(0,int(z)))
  r=z-i
  assert -.00001<=r<=1.00001
  p=self.p[i];q=self.p[i+1];a=self.u[i];b=self.u[i+1]
  off=q-p
  A=off*(3.*96.)-2.*a-b;B=off*(-2.*96.)+a+b
  u=a+r*(2.*A+r*3.*B)
  x=p+(r/96.)*(a+r*(A+r*B))
  return np.float32(x),np.float32(u)
 def __call__(self,t,der=0):
  if not der:
   if self.first:topology();self.first=False
   upload(*self.mesh(t))
  return self.proxy(t,der)
def plan(name,duration=None,dx=.01095):
 _,meta=original(name,duration)
 # Preserve the two lateral footprints of the previous packed map with
 # 4/3 the resolution on each axis. Its original UV transform stays exact.
 old=json.loads((ROOT/'data/detail_dive/domain.json').read_text())
 w=old['shape'][0]*old['dx'];h=old['shape'][1]*old['dx']
 ax=old['x0']+3*dx
 meta['area']=(ax,ax+w-8.01*dx,(h-8.01*dx)*.5,1.718,2.195)
 nx=int(np.ceil((meta['area'][1]-ax)/dx/8))*8+8;ny=int(np.ceil(2*meta['area'][2]/dx/8))*8+8
 assert abs(nx*dx-w)<1.e-5 and abs(ny*dx-h)<1.e-5
 print('Frame footprint',meta,nx,ny,'surface dx',dx,flush=True)
 return Skin(),meta
def check(f,dx=.01095,old=True):
 t=(f-1.)/24.
 if old:
  src=np.load(ACT/'source.npz')
  p=point(src['pre'+str(f)])
  u=np.zeros_like(p)
  proxy,_=original('dive')
 else:
  proxy=Skin();p,u=proxy.mesh(t)
 a=p.min(0);b=p.max(0)
 mn=a[:2]-.094
 nx,ny=(8*np.ceil(((b-a)[:2]+.19)/dx/8)).astype(int).tolist()
 sw=max(10,int(np.ceil(-a[2]/dx))+10)
 nz=int(np.ceil((max(0.,b[2])/dx+sw+10)/8))*8
 ensure(G.create(nx,ny,nz,sw,dx,.001,4,.986,float(mn[0]),float(mn[1])))
 topology()
 arr=np.ascontiguousarray(np.concatenate([proxy(t),proxy(t,1)],axis=1),'f')
 if old:arr[:,0:2,3]*=.884
 upload(p,u)
 ensure(G.step(arr.ctypes.data,len(arr),-1,1.82,12.))
 x=np.zeros((nz,ny,nx,4),'f')
 ensure(G.readContact(x.ctypes.data,0,nz))
 ensure(G.closeTank())
 info=x[...,3]
 inner=info<0
 lab,num=ndimage.label(inner,structure=np.ones((3,3,3)))
 big=np.sort(np.bincount(lab.ravel())[1:])[::-1]
 holes=ndimage.binary_fill_holes(inner)&~inner
 near=ndimage.map_coordinates(info,np.array([p[:,2]/dx+sw-.5,(p[:,1]-mn[1])/dx-.5,(p[:,0]-mn[0])/dx-.5]),order=1)*dx
 print(f,'vol in litres',round(inner.sum()*dx**3*1000,2),'voids',round(holes.sum()*dx**3*1000,2),'parts',num,'largest',big[:5],'error (mm) quantiles',np.round(np.quantile(near,[0,.05,.5,.94,.99,1.])*1000,2))
 img=np.concatenate([inner.sum(axis=1)[::-1],np.zeros((2,nx)),inner.sum(axis=0),np.zeros((2,nx)),inner[sw].astype('f')*27],axis=0)
 out=Image.fromarray((img*8).clip(0,255).astype(np.uint8))
 out.resize((out.width*3,out.height*3),Image.Resampling.NEAREST).save(HERE/('check%d.png'%f))
if __name__=='__main__':
 if sys.argv[1]=='probe':
  check(int(sys.argv[2]),old='new' not in sys.argv)
 else:
  coarse=sys.argv[1]=='lo'
  dx=.0146 if coarse else .01095
  H.prepare=lambda name,duration=None:plan(name,duration,dx)
  name=sys.argv[2]
  assert not Path('data',name+'_dive','0472.v').exists()
  H.run('dive',dx=dx,sub=31 if coarse else 42,it=24 if coarse else 28,npc=4,omega=1.846,alpha=.983 if coarse else .9865,vmax=12.,save=True,dest=name)
