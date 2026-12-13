"""Carry the look from the top of the board down to the impact. Metres, degrees, frames."""
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
def ease(t,a,b):
 z=((t-a)/(b-a)).clip(0.,1.)
 return z**3*(10.-15*z+6*z**2)
def path(amp=1.):
 base=np.load(root/'geometry'/'sub8.npy')
 q=base.astype('d')
 f=np.arange(len(q),dtype='d')+1.
 def arch(a,b,c,d):return ease(f,a,b)*ease(f,d,c)
 offset=arch(750.,819.,828.,894.)
 q[:,0]-=3.872*arch(758.,850.,850.,940.)*amp
 q[:,1]-=2.081*offset*amp
 q[:,2]-=.922*arch(755.,838.,851.,905.)*amp
 q[:,3]+=8.247*arch(762.,839.,839.,914.)
 q[:,6]-=1.053*arch(789.,839.,844.,913.)
 shift=arch(771.,821.,859.,900.)
 focus=12.711-7.031*ease(f,794.,857.)+8.428*ease(f,858.,900.)
 q[:,7]+=(focus-q[:,7])*shift
 # Replace the old peak by a paired rise and fall in the head.
 pitch=q[:,4].copy()
 t=(f-840.)
 target=8.845-32.619*ease(f,811.5,856.73)+25.87*ease(f,856.,906.)
 blend=arch(793.,816.,887.,919.)
 q[:,4]+=(target-pitch)*blend
 return q.astype('f')
def patch(sc,data):
 from mathutils import Matrix
 from math import radians
 cam=sc.camera
 def rot(a,axis):return Matrix.Rotation(a,3,axis)
 qr=[tuple((rot(-radians(y),'Z')@rot(radians(90.+p),'X')@rot(radians(r),'Z')).to_quaternion()) for y,p,r in data[:,3:6]]
 for j in range(1,len(qr)):
  if np.dot(qr[j],qr[j-1])<0:qr[j]=tuple(-x for x in qr[j])
 rotq=np.array(qr)
 base=np.load(root/'geometry'/'sub8.npy')
 mask=np.max(np.abs(data-base),axis=1)>1e-7
 assert not np.any(mask[:748]) and not np.any(mask[941:])
 adjusted=0
 for owner in [cam,cam.data]:
  act=owner.animation_data.action
  for curve in act.fcurves:
   cols={'location':data[:,:3],'rotation_quaternion':rotq,'dof.focus_distance':data[:,[7]],'lens':data[:,[6]]}
   if curve.data_path not in cols:continue
   values=cols[curve.data_path][:,curve.array_index]
   assert len(curve.keyframe_points)==len(data)
   old=np.empty((len(data),2),dtype='f')
   curve.keyframe_points.foreach_get('co',old.ravel())
   assert np.max(np.abs(old[~mask,1]-values[~mask]))<.00007,(curve.data_path,old[0],values[0])
   old[mask,1]=values[mask]
   curve.keyframe_points.foreach_set('co',old.ravel())
   curve.update()
   adjusted+=1
  act.update_tag()
  owner.update_tag()
 assert adjusted==9,adjusted
 sc.frame_set(1);return data
def apply(sc):
 return patch(sc,path())
if __name__=='__main__':
 import swan
 from frustum import projection
 b=swan.actor(swan.BOUNCE[4])
 raw=np.stack([b.p,swan.mouth(b),swan.finger(b,1),swan.finger(b,-1),swan.toes(b,1),swan.toes(b,-1)],1)
 xyz=swan.CubicSpline(b.t,raw)(np.arange(1441)/24.)
 q=path()
 targ=projection(xyz,q[:,None])
 spray=projection(np.array([20.24,74.03,0.]),q)
 for f in [*range(779,818,7),*range(818,846,3),*range(846,867,3),871,881,907]:
  v=targ[f-1];s=spray[f-1]
  print(f,q[f-1,4].round(1), 'pelvis',v[0,:2].round(2),'extent',v[:,1].min().round(2),v[:,1].max().round(2),'focus',round(v[0,2]-q[f-1,7],1),'splash',s.round(2))
 for p in [np.load('geometry/sub8.npy'),q]:
  v=np.gradient(p,axis=0)*24
  m=slice(747,931)
  for j in range(2):
   print('v a' if j else 'vel',abs(v[m]).max(0).round(2),'max speed',np.linalg.norm(v[m,:3],axis=1).max().round(3))
   if j==0:print('angles',v[793:913:6,4].round(1))
   v=np.gradient(v,axis=0)*24
