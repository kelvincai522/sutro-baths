"""Functional control rig in hip-local coordinates sampled at shutter resolution."""
import sys
sys.dont_write_bytecode=True
from stage import out,root,Study,Rotation,np
import perch as P
from perch import _unit,_norm,_mv,_dot,_q,_rotation,_transpose,_xyz,_x,_y,_z,_path,_ramp,_arc,_pulse,_mix,_basis,_hinge
from digits import hands,body,description
from grasp import parse,ORIGIN

def rot(yaw=0.,bend=0.,cant=0.):
 return _z(yaw)@_x(bend)@_y(cant)
def euler(m):return Rotation.from_matrix(m).as_euler('ZXY',degrees=True)
def axisangle(axis,deg):
 q=np.deg2rad(deg)*.5
 return _rotation(np.concatenate((np.cos(q)[...,None],_unit(axis)*np.sin(q)[...,None]),axis=-1))
def turn(axis,rot):
 # signed component of swing-twist decomposition around given axis.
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
class Player(P._Player):
 def __init__(self,k,f=None):
  d=np.load(out/'action.npz')
  self.k=k
  g=lambda name:d[str(k)+name]
  if f is None:f=g('f')
  self.i=((f-145.)*8.).round().astype(int)
  assert np.array_equal(g('f')[self.i],f)
  super().__init__(f,g('sk'),g('loc')[self.i],_q(g('root')[self.i]),g('q')[self.i],g('scale')[self.i])
  self.oldloc=self.loc.copy();self.orig=self.q.copy();self.raw=g('raw')[self.i];self.rest=g('rest')
  self.origR=_rotation(self.orig)
  self.which={v:i for i,v in enumerate(self.f)}
  self.rig=body(k)
  self.hands={j:hands(self.rig,j) for j in (9,16)}
  self.rail=parse(np.load(out/'trial2.npy'))
 def add(self,j,m,gain=1.,local=False):
  a=_rotation(self.q[:,j])
  self.set(j,a@m if local else m@a,gain)
 def world(self,old=False):
  p,r=(self.oldp,self.oldr) if old else self.pose()
  return (self.oldloc if old else self.loc)[:,None]+_mv(self.root[:,None],p),self.root[:,None]@r
 def delta(self):
  delta=self.q-self.orig
  delta[:,:,1:]=np.einsum('bji,tbj->tbi',self.rest,delta[:,:,1:])
  return delta
 def wrist(self,j,old=True):
  h=self.hands[j]
  pos,rot=self.world(old)
  return pos[:,j],rot[:,j]@h.U
 def rpose(self):
  M,offset,_=self.rail
  R=M@self.hands[9].U.T
  return ORIGIN+offset*.001,R
 def log(self,i):
  print('Rig',self.k,'time',self.f[i])
  pos,rot=self.world()
  rel=euler(_rotation(self.q[i]))
  for j in [1,2,3,4,5,6,7,8,9,13,14,15,16,21,22,23,24]:
   print(j,'position',pos[i,j].round(4),'rel',rel[j].round(2),'abs',euler(rot[i,j]).round(2),'link',self.links[j].round(4))
  for j in (9,16):
   a,b=np.diff(pos[i,j-2:j+1],axis=0)
   ax=_unit(a+b);pole=_unit(a-ax*_dot(a,ax))
   u=rot[i,j]@self.hands[j].U
   print(j,'bend',sweep(a,b).round(2),'pole',pole.round(3),'toward thumb',u[:,1].round(3),'palm',u[:,2].round(3),'along',u[:,0].round(3),'frame det',np.linalg.det(self.hands[j].U))
if __name__=='__main__':
 for k in (485,601):
  p=Player(k);i=p.which[150]
  p.log(i)
  print('local geometry', np.max(abs(p.world()[0][i]-Study('base',k).wskel[6])))
  if k==601:
   v,m=p.rpose();h=p.hands[9];M=p.rail[0]
   print('GRIP',v,'ray',M[:,0],'thumb',M[:,1],'palm',M[:,2],'hand pose',euler(m))
   print('angle forearm',sweep(p.links[8],h.U[:,0]))
   print('neutral bind ray',h.U[:,0],'forearm',_unit(p.links[8]))
   print('fingers',p.rail[2])
