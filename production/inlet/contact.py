"""Surface solves for the two opening jumps. Replay the saved Blender
mesh at every fractional step, with conservative cubic interpolation.
"""
from pathlib import Path
import numpy as np,sys,json
from scipy.interpolate import CubicSpline
here=Path(__file__).resolve().parent
root=here.parent
sys.path.insert(0,str(root))
from impact.surface import balanced as model
import hydro as H
from hydro import ensure
from secondary import secondary
from spec import pi
from slowpull import Z
G=model.G
class Frame:
 def __init__(self,query,tag):
  self.p=query['joints'];self.Q=query['rot']
  self.B=query['sk'][:,1]-query['sk'][:,0]
  self.s=H.reload_pose('action',secondary[tag][0]).s
 def point(self,k,ofs=(0.,0.,0.)):
  return self.p[:,k]+self.Q[:,k]@np.asarray(ofs)
class Skin(model.Skin):
 def __init__(self,tag):
  d=np.load(here/(tag+'_solid.npz'))
  self.f=d['f'];self.n=len(self.f)
  b=Frame(d,tag)
  _,self.c,self.az,_,_=secondary[tag]
  p=d['p']
  assert np.max(np.abs(np.diff(self.f)-.25))<1.e-6
  # Local X follows the direction of travel, so both events can use
  # the original footprint and hence precisely the same UV coordinates.
  self.p=np.ascontiguousarray((p-np.array([*self.c,0.]))@Z(np.rad2deg(self.az)),np.float32)
  self.u=np.ascontiguousarray(np.gradient(self.p,1./96.,axis=0),'f')
  caps=H.body_proxy(b,self.c,self.az)
  caps[...,3]*=.886
  self.proxy=CubicSpline((self.f-1.)/24.,caps)
  self.data=tag;self.first=True
  print(tag,'extent',self.f[[0,-1]],'size',self.p.shape,'fastest',np.linalg.norm(self.u,axis=2).max(),flush=True)
 def topology(self):
  d=np.load(here/(self.data+'.npz'))
  t=np.ascontiguousarray(d['bodyT'][np.isin(d['bodyM'],[0,5,6,7])],'i')
  n=self.p.shape[1]
  assert n==len(d['bodyV']) and np.min(t)>=0 and np.max(t)<n
  ensure(G.faces(n,len(t),t.ctypes.data))
  self.first=False
 def __call__(self,t,der=0):
  if not der:
   if self.first:self.topology()
   model.upload(*self.mesh(t))
  return self.proxy(t,der)
def layout(tag):
 old=json.loads((root/'data'/('wave_'+tag)/'domain.json').read_text())
 a=(2. if tag=='cove' else 1.5)
 dx=old['dx']/a
 _,meta=model.original(tag)
 for k in ['origin','angle','start','end']:
  assert np.allclose(meta[k],old[k])
 ax=old['x0']+dx*3.;w=old['shape'][0]*old['dx'];h=old['shape'][1]*old['dx']
 assert w/dx%8<.00001 and h/dx%8<.00001
 depth=1.685 if tag=='cove' else 1.849
 meta['area']=(ax,ax+w-8.02*dx,(h-8.02*dx)*.5,depth-3*dx,2.062)
 print('domain',tag,meta,'increment',dx,flush=True)
 return dx,meta
def solve(tag,run):
 dx,meta=layout(tag)
 skin=Skin(tag)
 a,b=meta['start'],meta['end']
 for t in [a/24.+.0001,(a+6.5)/24.,(a+9)/24.,b/24.]:
  p,v=skin.mesh(t)
  print('contact',t*24.+1.,p.min(axis=0).round(3),p.max(axis=0).round(3),'velocity',np.linalg.norm(v,axis=1).max())
 H.prepare=lambda name,duration=None:(skin,meta)
 if run=='check':return
 H.run(tag,dx=dx,sub=(41 if tag=='cove' else 35),it=28,npc=4,omega=1.846,alpha=.985,vmax=12.,save=True,dest=run)
if __name__=='__main__':solve(*sys.argv[1:])
