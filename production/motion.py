"""Articulated performances. All coordinates in metres, all angles in degrees.
Motions are baked as ordinary Blender actions, with the body's axes left, back, up."""
import os,sys,math,random,json
from pathlib import Path
import numpy as np
from functools import lru_cache
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial.transform import Rotation
from spec import SLIDES,BOARDS,DIVIDERS,D,P,bed,local2world
pi=math.pi;deg=pi/180
sin=np.sin;cos=np.cos
def unit(x):
 x=np.asarray(x)
 return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
def v3(x=0.,y=0.,z=0.):
 return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def mv(A,v):
 return (A@np.asarray(v)[...,None])[...,0]
def rot(axis,d):
 a=np.asarray(d)*deg
 c=cos(a);s=sin(a)
 out=np.zeros(c.shape+(3,3))
 u=(axis+1)%3;v=(axis+2)%3
 out[...,axis,axis]=1.
 out[...,u,u]=c;out[...,v,v]=c
 out[...,v,u]=s;out[...,u,v]=-s
 return out
def Rx(d):return rot(0,d)
def Ry(d):return rot(1,d)
def Rz(d):return rot(2,d)
def trans(R):return np.swapaxes(R,-1,-2)
def basis(down,forward):
 z=-unit(down)
 x=unit(np.cross(-np.asarray(forward),z))
 y=np.cross(z,x)
 return np.stack([x,y,z],axis=-1)
def qsmooth(R):
 shape=R.shape[:-2]
 q=Rotation.from_matrix(R.reshape(-1,3,3)).as_quat()[:,[3,0,1,2]].reshape(shape+(4,))
 s=np.where((q[:-1]*q[1:]).sum(axis=-1)<0,-1.,1.)
 q[1:]*=np.cumprod(s,axis=0)[...,None]
 return q
def ease(t,a=0.,b=1.):
 s=np.clip((np.array(t)-a)/(b-a),0,1)
 return s*s*(3.-2*s)
def mix(a,b,x):
 return np.asarray(a)+(np.asarray(b)-a)*np.asarray(x)
def bump(t,a,b,c,d):return ease(t,a,b)*ease(t,d,c)
def pulse(t,v,width):return np.exp(-((t-v)/width)**2)
def keys(t,pairs,calc='s'):
 tt,v=zip(*pairs)
 if calc=='s':return PchipInterpolator(tt,v)(np.clip(t,tt[0],tt[-1]))
 elif calc=='l':return np.interp(t,tt,v)
 return CubicSpline(tt,v,bc_type='clamped')(np.clip(t,tt[0],tt[-1]))
def cycle(t,points):
 xp,yp=zip(*points)
 return CubicSpline(xp+(1,),yp+(yp[0],),bc_type='periodic')(np.mod(t,1))
def smooth_clamp(t,a,b,blend=.34):
 s=np.clip((t-a)/blend,0,1)
 d=np.clip((b-t)/blend,0,1)
 return np.where(t<a+blend,a+.5*blend*s*s,np.where(t>b-blend,b-blend-.5*blend*d*d,t-.5*blend))
def ranges(seq):
 return np.unique(np.concatenate([np.append(np.arange(a,b,s/24.),b) for a,b,s in seq]).round(7))
def frames(a=0,b=60,step=6.):
 return ranges([(a,b,step)])
def unroll(t,period,phase):
 return (t+phase)/period
def project(tangent,axis):
 return tangent-(tangent*axis).sum(axis=-1,keepdims=True)*axis
def ik2(v,pole,l1,l2):
 # Two links in the plane set by a pole.
 line=unit(v)
 a=unit(project(np.asarray(pole),line))
 ln=np.clip(np.linalg.norm(v,axis=-1),abs(l2-l1)+1e-5,l1+l2-.00001)
 u=(ln*ln+l1*l1-l2*l2)/(2*ln)
 p=line*u[...,None]+a*np.sqrt(np.maximum(l1*l1-u*u,0.))[...,None]
 q=line*ln[...,None]-p
 return p,q
@lru_cache(None)
def read(key):
 d=np.load(Path('geometry/people')/(key+'.npz'))
 return d['sk'].astype(float),d['parents'],json.loads(str(d['meta']))
class Body:
 def __init__(self,key,t):
  self.key=key;self.t=t;self.n=n=len(t)
  self.sk,self.parents,self.info=read(key)
  self.h=self.info['height'];self.s=self.h/1.745
  self.hip=self.info['hip'][2]
  self.f=key[1]=='f';self.suit=key[0]=='s'
  self.Q=np.tile(np.eye(3),(n,len(self.sk),1,1))
  self.world=np.tile(np.eye(3),(n,1,1))
  self.p=v3(0,0,self.hip+t*0)
  self.B=self.sk[:,1]-self.sk[:,0]
  self.length=np.linalg.norm(self.B,axis=-1)
  self.h0=self.sk[12,0,2]+self.hip
  self.corr=np.tile(np.eye(3),(len(self.sk),1,1))
  for side,num in [(1,0),(-1,7)]:
   u,f,h=self.B[[7+num,8+num,9+num]]
   U=trans(basis(u,f))
   F=Rx(np.arccos(unit(u)@unit(f))/deg)@U
   H=trans(basis(h,U[1]*-1))
   self.corr[num+7:num+10]=[U,F,H]
   self.corr[num+10]=trans(basis(self.B[num+10],[0,-1.,0]))
   self.corr[num+11]=trans(basis(self.B[num+11],[0,-1.,0]))
 def clone(self):
  clone=Body(self.key,self.t)
  clone.p=self.p.copy()
  clone.Q=self.Q.copy()
  clone.world=self.world.copy()
  return clone
 def fr(self):return self.t*24+1
 def put(self,x=0,y=0,z=0,angle=0,dx=0,dy=0,dz=0,pitch=0,roll=0,hip=None):
  A=Rz(angle)
  self.world[:]=A@Rx(pitch)@Ry(roll)
  self.p[:]=v3(x,y,z)+mv(A,v3(dx,dy,dz+(self.hip if hip is None else hip)))
  return self
 def foot(self,s):
  k=12+(0 if s>0 else 7)
  foot=self.loc(k)
  return foot+mv(self.Q[:,k],v3(0,-.045,-self.h0))
 def floor(self,z=0.):
  low=np.minimum(self.foot(1)[:,2],self.foot(-1)[:,2])
  self.p[:,2]=z-low
 def loc(self,bone):
  curr=bone
  pos=np.zeros((self.n,3))
  while self.parents[curr]>=0:
   prev=self.parents[curr]
   pos+=mv(self.Q[:,prev],self.sk[curr,0]-self.sk[prev,0])
   curr=prev
  return pos
 def point(self,bone,ofs=(0,0,0),local=False):
  v=self.loc(bone)+mv(self.Q[:,bone],np.asarray(ofs))
  if not local:v=self.p+mv(self.world,v)
  return v
 def gaze(self,pitch=0,turn=0,roll=0):
  self.Q[:,4]=self.Q[:,3]@Rz(turn*.49)@Rx(-np.asarray(pitch)*.51)@Ry(np.asarray(roll)*.51)
  self.Q[:,5]=self.Q[:,4]@Rz(turn*.51)@Rx(-np.asarray(pitch)*.49)@Ry(np.asarray(roll)*.49)
  self.face()
 def face(self,lid=0,jaw=0,look=0,lift=0):
  self.Q[:,20]=self.Q[:,5]@Rx(jaw)
  self.Q[:,21]=self.Q[:,5]@Rx(24.7*lid)
  self.Q[:,22]=self.Q[:,5]@Rx(-8.9*lid)
  self.Q[:,23]=self.Q[:,5]@Rz(np.asarray(look)*.59)@Rx(-lift)
  self.Q[:,24]=self.Q[:,23]
 def spine(self,lean=0,turn=0,side=0,waist=0,sway=0,tilt=0):
  self.Q[:,0]=Rz(waist)@Ry(sway)@Rx(tilt)
  for i,(flex,twist) in enumerate([(lean*.43,turn*.24),(lean*.36,turn*.39),(lean*.21,turn*.37)]):
   self.Q[:,i+1]=self.Q[:,i]@Rx(flex)@Rz(twist)@Ry(side*(.48-.145*i))
  self.Q[:,[4,5,6,13]]=self.Q[:,3:4]
 def collar(self,s,rise=0,shrug=0):
  j=6 if s>0 else 13
  self.Q[:,j]=self.Q[:,3]@Rz(-s*shrug)@Ry(-s*rise)
 def arm(self,s,swing=0,bend=12,open=6,twist=-6,spin=0,flick=0,wrist=0,lift=0,shrug=0,custom=None):
  j=7 if s>0 else 14
  self.collar(s,lift,shrug)
  U=self.Q[:,j-1]@(Rz(s*0)@Rx(-swing)@Ry(-s*open)@Rz(s*twist) if custom is None else custom)
  # Proximal upper arm and wrist share forearm pronation.
  F=U@Rx(-bend)
  self.Q[:,j]=U@self.corr[j]
  self.Q[:,j+1]=F@Rz(s*spin*.38)@self.corr[j+1]
  self.Q[:,j+2]=F@Rz(s*spin)@Rx(-flick)@Ry(s*wrist)@self.corr[j+2]
 def reach(self,s,pos,pole=None,lift=0,shrug=0,spin=0,flex=0,hand=None,world=False):
  j=7 if s>0 else 14
  self.collar(s,lift,shrug)
  vv=np.asarray(pos)
  if world:vv=mv(trans(self.world),vv-self.p)
  v=vv-self.loc(j)
  if pole is None:pole=v3(s*.68,.36,-.94)
  u,f=ik2(v,pole,self.length[j],self.length[j+1])
  A=basis(u,f);B=basis(f,-u)
  self.Q[:,j]=A@self.corr[j]
  self.Q[:,j+1]=B@Rz(s*spin*.339)@self.corr[j+1]
  self.Q[:,j+2]=((B@Rz(s*spin)@Rx(-flex)) if hand is None else hand)@self.corr[j+2]
 def leg(self,s,raise_=0,bend=2,open=3,toe=0,twist=3,point=None,yaw=None,relative=False):
  j=10 if s>0 else 17
  B=self.Q[:,0] if relative else np.eye(3)
  U=B@Ry(-s*open)@Rx(-raise_)@Rz(s*twist)
  F=U@Rx(bend)
  self.Q[:,j]=U@self.corr[j]
  self.Q[:,j+1]=F@self.corr[j+1]
  self.Q[:,j+2]=Rz(s*(twist if yaw is None else yaw))@Rx(toe) if point is None else F@Rx(point)
 def plant(self,s,p,angle=0,toe=0,heel=0,knee=0,pole=None):
  j=10 if s>0 else 17
  target=p+mv(Rz(angle)@Rx(toe),v3(0,heel,self.h0))
  point=target-self.loc(j)
  pole=mv(Rz(angle),v3(s*knee,-1,0)) if pole is None else pole
  u,f=ik2(point,pole,self.length[j],self.length[j+1])
  self.Q[:,j]=basis(u,-f)@self.corr[j]
  self.Q[:,j+1]=basis(f,u)@self.corr[j+1]
  self.Q[:,j+2]=Rz(angle)@Rx(toe)
 def local(self):
  rot=self.Q.copy()
  rot[:,1:]=trans(self.Q[:,self.parents[1:]])@self.Q[:,1:]
  return rot
 def export(self):
  return {'fr':np.array(self.fr(),dtype='f'),'loc':np.float32(self.p),'root':np.float32(qsmooth(self.world)),'local':np.float32(qsmooth(self.local()))}
 def blend(self,b,x,include=None,root=True):
  if root:
   self.p=mix(self.p,b.p,x[:,None])
   self.world=slerp(self.world,b.world,x)
  if include is None:include=slice(None)
  qa=self.Q[:,include];qb=b.Q[:,include]
  self.Q[:,include]=slerp(qa,qb,x)
  return self
def slerp(A,B,f):
 # Follow a continuous branch on SO(3) for each separate transition. This
 # prevents the recovery of an overhead arm choosing opposite arcs a frame apart.
 out=A.copy()
 out[f>=1.]=B[f>=1.]
 ix=np.flatnonzero((f>0)&(f<1))
 for z in np.split(ix,np.flatnonzero(np.diff(ix)>1)+1):
  if not len(z):continue
  relative=trans(A[z])@B[z]
  q=qsmooth(relative).reshape(len(z),-1,4)
  j=np.argmin(abs(f[z]-.5))
  q*=np.where(q[j,:,0]<0.,-1.,1.)[None,:,None]
  size=np.linalg.norm(q[:,:,1:],axis=-1)
  angle=2*np.arctan2(size,q[:,:,0])
  dr=q[:,:,1:]*(angle/np.maximum(size,1.e-11)*f[z,None])[:,:,None]
  out[z]=A[z]@Rotation.from_rotvec(dr.reshape(-1,3)).as_matrix().reshape(relative.shape)
 return out
def dump(name,actors,meta=None):
 all_={}
 desc=[]
 for i,(body,kw) in enumerate(actors):
  m=kw.copy()
  m.update(key=body.key)
  desc.append(m)
  for k,v in body.export().items():all_[str(i)+'_'+k]=v
 p=Path('geometry/perf');p.mkdir(exist_ok=True)
 (p/(name+'.json')).write_text(json.dumps(dict(people=desc,info=meta),default=lambda a:a.tolist()))
 np.savez(p/(name+'.npz'),**all_)
