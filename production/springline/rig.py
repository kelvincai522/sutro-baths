"""Temporal study in the original actuator reference frame."""
import sys
sys.dont_write_bytecode=True
from stage import out,root,Rotation,np,proj,paint,text,board,palette
import perch as P
from perch import _unit,_norm,_dot,_xyz,_q,_rotation,_mv,_x,_y,_z,_ramp,_arc,_pulse,_path,_transpose,_mix
from digits import hands,body
from functools import lru_cache
from swanfall import skin_transforms,pose,move
from winding import original_surface
@lru_cache(None)
def ref():
 b=body(54)
 b.hands={j:hands(b,j) for j in (9,16)}
 return b
def euler(m):return Rotation.from_matrix(m).as_euler('ZXY',degrees=True)
def axisangle(axis,deg):
 q=np.deg2rad(deg)*.5
 return _rotation(np.concatenate((np.cos(q)[...,None],_unit(axis)*np.sin(q)[...,None]),axis=-1))
def turn(axis,rot):
 q=_q(rot)
 a=np.rad2deg(np.arctan2(_dot(q[...,1:],_unit(axis)),q[...,0]))*2.
 return (a+180.)%360.-180.
def sweep(a,b):
 return np.rad2deg(np.arccos(_dot(_unit(a),_unit(b)).clip(-1.,1.)))
def fromto(a,b):
 a=_unit(a);b=_unit(b)
 return _rotation(np.concatenate(((1.+_dot(a,b))[...,None],np.cross(a,b)),axis=-1))
def blend(a,b,w):
 return _rotation(_mix(_q(a),b,w))
def curve(f,key,v):
 v=np.array(v)
 return np.stack([np.interp(f,key,u) for u in v.reshape(len(key),-1).T],axis=1).reshape((len(f),)+v.shape[1:])
class Rig(P._Player):
 def __init__(self,f,src='auto'):
  f=np.array(f,float).reshape(-1)
  b=ref()
  if src=='auto':src='pond' if (out/'action.npz').exists() else 'perf'
  self.src=src
  if src=='perf':
   d=np.load('geometry/perf/dive.npz')
   a={k[2:]:d[k] for k in d.files if k.startswith('0_')}
   sk=b.data['sk'].astype(float)
   self.v=b.data['v'].astype(float)
   self.w=b.data['w'].astype(float)/255.
   self.t,self.m=b.data['f'],b.data['mi']
   scale=None
  else:
   a=np.load(out/'action.npz')
   sk=a['sk'].astype(float)
   self.v=a['v'].astype(float)
   self.w=a['w'].astype(float)
   self.t,self.m=a['t'],a['m']
   scale=np.broadcast_to(a['scale'],(len(f),3)).copy()
  assert self.w.shape[1]==25
  self.raw=a
  self.hands=b.hands
  read=lambda k:curve(f,a['fr'],a[k])
  super().__init__(f,sk,read('loc'),read('root'),read('local'),scale)
  self.restq=self.q.copy()
  self.mat=np.zeros(len(self.v),int)
  self.mat[self.t]=self.m[:,None]
 def world(self,v,i=None):
  if i is None:return self.loc[:,None]+_mv(self.root[:,None],v*self.scale[:,None])
  return self.loc[i]+(v*self.scale[i])@self.root[i].T
 def index(self,f):
  i=np.flatnonzero(abs(self.f-f)<1.e-5)
  assert len(i);return int(i[0])
 def camera(self,i):
  q=self.raw
  return tuple(curve(self.f[i:i+1],q['camfr'],q[k])[0] for k in ('cam','eye'))
 def skin(self,i,rig=None,base=None,consistent=False):
  if rig is None:rig=self.oldp,self.oldr
  if base is None:base=self.v
  c,r=rig[0][i],rig[1][i]
  if consistent:
   R,t=skin_transforms(self.sk,c,r,self.w)
   return move(R,base)+t
  return original_surface(self.sk,c,r,self.w,base)
 def add(self,j,rot,gain=1.,local=False):
  p,r=self.pose()
  M=r[:,j]@rot if local else rot@r[:,j]
  self.set(j,_transpose(r[:,P.TREE[j]])@M,gain)
 def report(self,j=9):
  h=self.hands[j]
  p,r=self.pose()
  U=r[:,j]@h.U
  mc=h.joint[2,0]
  line=_unit(_mv(U,mc))
  front=U[:,:,0];thumb=U[:,:,1]
  h2=25-j
  a,b,c=p[:,j-2],p[:,j-1],p[:,j]
  u,v=b-a,c-b
  down=self.world(p)
  for i,f in enumerate(self.f):
   def vc(x):return ' '.join('%+4.0f'%t for t in x*1000.)
   print('%6.2f'%f,'S',vc(a[i]),'E',vc(b[i]),'W',vc(c[i]),'gap %4.0f'%(_norm(c[i]-p[i,h2])*1.e3),'u',vc(_unit(v[i])*.1),'mc',vc(line[i]*.1),'f',vc(front[i]*.1),'thumb',vc(thumb[i]*.1),'EL %2.1f WR %2.1f F %2.1f'%(sweep(u[i],v[i]),sweep(v[i],line[i]),sweep(v[i],front[i])),'z %1.2f'%down[i,j,2])
if __name__=='__main__':
 rig=Rig([383.,388.,390.,392.,394.,395.,397.,399.,401.,403.,405.,406.,408.,410.,412.,414.,415.,416.,417.,418.])
 rig.report()
 for j,h in rig.hands.items():
  print(j,'Hand U',h.U.round(3),'ref bone',(_unit(rig.links[j])@h.U).round(4),'forearm',(_unit(rig.links[j-1])@h.U).round(4))
