"""Recover local phalanx bind frames and preserve the shape of the fingertip pads."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
out=Path(__file__).resolve().parent
sys.path[:0]=[str(out),str(out.parent)]
import json,numpy as np
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
from types import SimpleNamespace as NS
from perch import _x,_y,_z,_unit,_norm,_dot,_ramp,_arc,_pulse
from knucklemotion import relax
import tailoring as T

def body(k):
 woman=k==601
 i=10 if woman else 1
 key='bf10' if woman else 'bm01'
 data=np.load('geometry/people/'+key+'.npz')
 meta=json.loads(data['meta'].item())
 rng=T.random.Random(4537+298*i+17*woman+98)
 if woman:a=[.15,.817,.033]
 else:
  af=rng.uniform(0,.09);as_=rng.uniform(.0,.209)
  a=[1.-af-as_,as_,af]
 age=rng.uniform(.0,.23)
 height=rng.uniform(1.617,1.751) if woman else rng.uniform(1.676,1.885)
 muscle=rng.uniform(-.14,.37) if woman else rng.uniform(.098,.67)
 mass=rng.uniform(-.283,.348)
 assert age==meta['age'] and height==meta['height'] and mass==meta['mass']
 v=T.faceshape(T.morph(meta['sex'],a,age,muscle,mass),i+11+19*woman,age)
 mag=height/np.ptp(v[:13380,1]);bottom=v[:13380,1].min()
 v=T.zup(v*mag)
 v[:,2]-=bottom*mag
 v-=meta['hip']
 p,f,w,u,idx=T.part('body',v)
 c=T.ref[idx];x=np.abs(c[:,0]);z=c[:,2];arm=T.weight_sum(w,['Upper arm','Forearm','Hand'])
 if woman:keep=(z>1.291)|(arm>.22)|(z<.554)
 else:keep=(z>1.244)|(arm>.036)|(z<meta['hem']+.054)
 mapping=idx[np.unique(f[keep[f].any(axis=1)])]
 return NS(k=k,i=i,v=v,data=data,mapping=mapping)

def hands(b,j):
 data=b.data;v=b.v;mapping=b.mapping
 assert j in (9,16)
 sign=1 if j==9 else -1;side='.L' if j==9 else '.R'
 q=T.bone_ends(v)
 ends=np.array([[q['finger%d-%d'%(d,n)+side] for n in range(1,4)] for d in range(1,6)])
 joint=np.concatenate([ends[:,:,0],ends[:,2:,1]],axis=1)
 assert np.max(abs(joint[:,1:]-ends[:,:,1]))<1.e-6
 center=data['sk'][j,0]
 axis=_unit(joint[1,0]-joint[4,0])
 along=_unit(joint[2,3]-joint[2,0])
 around=_unit(np.cross(axis,along))
 U=np.column_stack((along,_unit(np.cross(along,around)),-sign*around))
 weights=np.zeros((len(v),5,3))
 for i in range(5):
  for d in range(3):
   a,f=np.array(T.wfile['finger%d-%d'%(i+1,d+1)+side]).T
   weights[a.astype(int),i,d]=f
 weights=weights[mapping]
 active=np.unique(data['f'][data['mi']==0])
 ids=active[data['w'][active,j]>20]
 back=np.full(len(data['v']),-1)
 back[ids]=np.arange(len(ids))
 tri=back[data['f']];tri=tri[tri.min(axis=1)>=0]
 assert np.max(abs(T.fingers(v,True,b.i)[mapping[ids]]-data['v'][ids]))<1.e-6
 mm=lambda a:((a-center)@U)*1000.
 return NS(k=b.k,j=j,ref=mm(v[mapping[ids]]),ids=ids,tri=tri,weights=weights[ids],axis=axis,along=along,around=around,
           sign=sign,U=U,center=center,joint=mm(joint),base=mm(data['v'][ids]))

def description(h,p):
 for j in range(5):
  angle=[]
  for m in range(3):
   mask=h.weights[:,j,m]>.57
   before=h.ref[mask];after=p[mask]
   mean=before.mean(0)
   M=(after-after.mean(0)).T@(before-mean)
   u,_,vt=np.linalg.svd(M)
   q=u@vt@(h.joint[j,m+1]-h.joint[j,m])
   angle.append([np.arctan2(q[1],q[0]),np.arctan2(q[2],np.hypot(q[0],q[1]))])
  out=np.rad2deg(angle)
  if j>0:out[1:,1]=np.diff(out[:,1])
  print(j,out.round(1).ravel())

def apply(h,pose):
 # Each hinge is seated in the moving proximal joint, hence no stretching
 # of the bone chain. Preserve the rotation of the nail relative to the pad.
 targets=[]
 jets=[]
 for j,angles in enumerate(pose):
  if j:
   yaw,bend,pip,dip=angles
   pointing=np.array([yaw,yaw*.77,yaw*.49])
   # The ring and little fingers turn slightly towards the scaphoid.
   thumbward=(j-2.)*max(0.,bend)*.117
   pointing[1:]+=thumbward*np.array([.46,1.])
   tilt=np.array([bend,bend+pip,bend+pip+dip])
  else:
   pointing,tilt=angles.reshape(3,2).T
  d=np.diff(h.joint[j],axis=0)
  az=np.rad2deg(np.arctan2(d[:,1],d[:,0]))
  el=np.rad2deg(np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1])))
  rotation=_z(pointing)@_y(-tilt)
  if j==0: # small axial opposition at the base of the thumb
   rotation=rotation@_x(-.23*(43.-pointing[0]))
  rotation=rotation@_y(el)@_z(-az)
  pos=h.joint[j,0].copy()
  transforms=np.zeros((3,3,4))
  tips=[pos.copy()]
  for n in range(3):
   transforms[n,:,:3]=rotation[n]
   transforms[n,:,3]=pos-rotation[n]@h.joint[j,n]
   pos+=rotation[n]@d[n]
   tips.append(pos.copy())
  targets.append(transforms)
  jets.append(tips)
 T=np.vstack(targets)
 wt=h.weights.reshape(len(h.ids),15)
 wt=np.c_[wt,np.maximum(0.,1.-wt.sum(1))]
 wt/=wt.sum(1,keepdims=True)
 T=np.concatenate([T,np.eye(4)[None,:3,:]])
 # Blend rotations before correcting the skin around each joint.
 q=Rotation.from_matrix(T[:,:,:3]).as_quat(canonical=True)
 tx=T[:,:,3]
 qv,qs=q[:,:3],q[:,3:]
 dual=np.c_[tx*qs+np.cross(tx,qv),-_dot(tx,qv)]*.5
 qr=wt@q;d=wt@dual
 norm=_norm(qr)[:,None]
 qr/=norm;d/=norm
 delta=2.*(-d[:,3:]*qr[:,:3]+qr[:,3:]*d[:,:3]-np.cross(d[:,:3],qr[:,:3]))
 points=Rotation.from_quat(qr).apply(h.ref)+delta
 return points,np.array(jets)

def report(h,p):
 region=[np.where((h.weights[:,j,1:].sum(1)>.25)|(h.weights[:,j,0]>.9))[0] for j in range(5)]
 print('d',end=' ')
 for i,j in [(0,1),(0,2),(1,2),(2,3),(3,4)]:
  print('%.1f'%cKDTree(p[region[i]]).query(p[region[j]])[0].min(),end=' ')
 e=np.sort(np.vstack((h.tri[:,[0,1]],h.tri[:,[1,2]],h.tri[:,[2,0]])),axis=1)
 r=_norm(p[e[:,0]]-p[e[:,1]])/_norm(h.ref[e[:,0]]-h.ref[e[:,1]])
 print('edge',np.percentile(r,[0,.5,5,95,99.5,100]).round(3))
def fitpose(h,curves):
 pose=[np.array(row) for row in curves]
 goal,jets=apply(h,pose)
 weight=h.weights.sum((1,2))
 out=h.ref+1.e3*relax(h.ref*.001,goal*.001,_ramp(weight,.018,.63),h.tri,None,steps=15)
 return out,jets
def inspect():
 for k in (485,601):
  b=body(k)
  for j in (9,16):
   h=hands(b,j)
   print('Body',k,j,'points',len(h.ids),'triangles',len(h.tri),'joint starts',h.joint[:,0].round(3))
   print('Weights > .0001',np.sum(h.weights.sum((1,2))>.0001),'hand minima',np.min(b.data['w'][h.ids[h.weights.sum((1,2))>.0001],j]))
   description(h,h.base)
   report(h,h.base)
if __name__=='__main__':inspect()
