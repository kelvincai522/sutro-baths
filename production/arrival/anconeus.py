"""Share skin twist along the forearm and broaden the elbow's flexion zone."""
import sys
sys.dont_write_bytecode=True
from action import *
from action import (_unit,_norm,_mv,_dot,_q,_rotation,_transpose,_xyz,
                    _x,_y,_z,_path,_ramp,_arc,_pulse,_mix,_basis,_hinge)

def shift(p,weight=.99,start=-.077,end=.081,twstart=.006,twend=.169):
 k=p.k;j=8
 f=p.f
 h=p.hands[9];o=p.rig.data
 V=o['v'].astype(float);W=o['w'].astype(float)
 W/=W.sum(1,keepdims=True)
 skin=np.arange(len(V))
 elbow=p.sk[j,0]
 axis=_unit(p.links[j]);across=_unit(axis+_unit(p.links[j-1]))
 rel=V[skin]-elbow
 y=rel@across;d=rel@axis
 idx=skin[(y>start-.042)&(d<twend+.017)&((W[skin,j]+W[skin,j-1])>.9999)]
 v=V[idx]-elbow
 w=W[idx,j]
 # The biceps and forearm both keep part of their length at the crease.
 # Allow the deepest fold to be a little sharper than the outer surface.
 flex=_ramp(v@across,start,end)
 spread=w+(flex-w)*weight
 twist=_ramp(v@axis,twstart,twend)
 q=_unit(p.q[:,j]);q=np.where(q[:,0:1]<0.,-q,q)
 R=_rotation(q)
 angle=turn(axis,R)
 swing=R@axisangle(np.broadcast_to(axis,(len(f),3)),-angle)
 I=np.array([1.,0.,0.,0.])
 def influence(r,gain):
  s=_q(r);s*=np.where(s[:,0:1]<0.,-1.,1.)
  return _rotation(I+gain[None,:,None]*(s[:,None]-I))
 original=influence(R,w)
 desired=influence(swing,spread)
 A=np.broadcast_to(axis,(len(f),len(idx),3))
 desired=desired@axisangle(A,angle[:,None]*twist[None])
 moved=_mv(_transpose(original)@desired,v)
 gain=_arc(f,145.,149.,172.,186.) if k==485 else _arc(f,161.,168.5,207.,213.)
 delta=(moved-v)*gain[:,None,None]
 return idx,delta

def combined(p,other=None,**kw):
 ids,d=shift(p,**kw)
 def patch(b,i):
  if other is not None:other(b,i)
  b[ids]+=d[i]
 return patch

def count(p,weights):
 from practice import generate
 from inside import crossing
 a=Study('base',p.k)
 skin=a.m==0
 aim=a.w[:,7]+a.w[:,8]>.9999
 z=(a.v-p.sk[8,0])@_unit(p.links[7]+p.links[8])
 mask=aim&(abs(z)<.16)
 t=a.t[skin&mask[a.t].all(1)]
 ids=np.unique(t)
 e=np.unique(np.sort(np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]])),axis=1),axis=0)
 t=np.searchsorted(ids,t)
 base=_norm(a.v[e[:,0]]-a.v[e[:,1]])
 for kw in weights:
  if kw is None:patch=None
  else:patch=combined(p,None,**kw)
  b=generate(p,patch)
  hits=np.array([len(crossing(v[ids],t)) for v in b.posed])
  dist=_norm(b.posed[:,e[:,0]]-b.posed[:,e[:,1]])
  ratios=dist/base
  print(p.k,kw,'cross',hits.tolist(),'edges',np.percentile(ratios,[0,.1,1,99,99.9,100]).round(3),flush=True)
if __name__=='__main__':
 from practice import armature
 for k,times in ((485,[146,148,151,154,156,158,161,164,167,170]),(601,[171,173,175,179,182,187,195,199,201,203,205,207])):
  p=Player(k,np.array(times,dtype=float));armature(p)
  count(p,[None,{},dict(weight=1.),dict(weight=.58),dict(weight=.95,start=-.04,end=.048),dict(weight=.95,start=-.067,end=.073)])
