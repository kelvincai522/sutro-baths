"""Recover phalanx lengths, pose from the neutral mesh and preserve digit thickness."""
import sys
sys.dont_write_bytecode=True
from phalanges import hand,out
from draw import paint,Frames,_norm,_unit,_dot,_x,_y,_z
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
from knucklemotion import relax
from PIL import Image,ImageDraw
from perch import _ramp

# Thumb headings and elevations (absolute), four fingers with proximal
# heading and elevation, then the angles of the interphalangeal joints.
# Angles are in the natural plane of the middle finger of this actor.

rest=[[36,36,17,13,-6,5],[4,9,24,14],[1,14,29,15],[-2,20,34,18],[-6,24,39,19]]
loose=[[37,36,18,13,-5,5],[4,7,21,13],[1,12,26,14],[-2,17,32,17],[-6,22,37,18]]
guard=[[35,36,15,14,-6,6],[3,11,27,14],[1,17,32,16],[-2,22,37,19],[-6,27,41,20]]
opening=[[38,33,27,10,7,4],[4,-4,15,6],[0,1,19,8],[-3,8,24,10],[-8,17,32,15]]
address=[[41,34,25,7,6,5],[2,-7,10,6],[2,-2,14,8],[0,5,18,10],[-8,14,26,14]]
flick=[[41,34,24,11,6,9],[7,-12,8,5],[0,-1,18,10],[-2,9,22,10],[-6,18,28,15]]
signal=[[34,39,15,17,-13,9],[4,-11,7,4],[2.4,41,60,31],[-2.3,44,62,34],[-6.4,48,62,34]]
allow=[[33,39,14,16,-14,10],[3,-8,9,6],[2.6,45,62,32],[-2.5,48,63,34],[-6.4,51,63,35]]
gather=[[35,39,17,13,-14,6],[4,18,33,17],[2,25,45,25],[-1.25,34,52,28],[-3,36,56,29]]
offer=[[40,34,25,11,7,4],[4,4,17,11],[1,-1,17,8],[-2,4,18,11],[-7,11,22,12]]
relief=[[40,34,26,10,3,8],[2,6,20,11],[1,9,22,12],[-2,14,26,15],[-6,14,29,14]]
closing=[[35,36,17,14,-7,9],[1,7,24,13],[0,16,27,15],[-2,23,34,18],[-6,30,40,19]]
beat=[(852,rest),(876,loose),(899,rest),(922,guard),(939,rest),(952,guard),(961,rest),
      (966,opening),(969.5,address),(974,flick),(979,signal),(984,allow),
      (990.5,gather),(994,gather),(999,relief),(1006.5,offer),(1011.5,offer),(1016,relief),(1023,closing),
      (1031,rest),(1038,loose),(1053,guard),(1078,rest),(1093,rest)]
def timing(frames):
 # Extensors lead in the index finger, while the two outer fingers close
 # before the middle one. The pad follows the proximal joint.
 result=[]
 for j in range(5):
  delay=np.array([.6,-.76,.68,-.1,-.89])[j]
  data=np.float64([b[j] for _,b in beat])
  when=np.array([f for f,b in beat])
  interp=PchipInterpolator(when,data,axis=0)
  t=frames-delay
  vals=interp(t.clip(when[0],when[-1]))
  for m,dt in ((2,.5),(3,.86)):
   vals[:,m]=interp((t-dt).clip(when[0],when[-1]))[:,m]
  result.append(vals)
 return result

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

def poseat(h,fr,blend=True,steps=13):
 poses=timing(np.atleast_1d(fr))
 src=np.load(out/'broad.npz')
 key=src['142Expression']
 weight=h.weights.sum((1,2))
 strength=_ramp(weight,.018,.63)
 for i,f in enumerate(fr):
  goal,joints=apply(h,[a[i] for a in poses])
  target=h.ref+1000.*relax(h.ref*.001,goal*.001,strength,h.tri,None,steps=steps) if steps else goal
  original=h.now+np.interp(f,src['frames'],key)*h.move
  gain=_ramp(f,852.,865.)*_ramp(f,1093.,1076.)
  mask=_ramp(weight,.001,.055)
  if blend:target=original+(target-original)*(gain*mask[:,None])
  yield target,original,joints

def report(h,p):
 region=[np.where((h.weights[:,j,1:].sum(1)>.25)|(h.weights[:,j,0]>.9))[0] for j in range(5)]
 print('d',end=' ')
 for i,j in [(0,1),(0,2),(1,2),(2,3),(3,4)]:
  print('%.1f'%cKDTree(p[region[i]]).query(p[region[j]])[0].min(),end=' ')
 e=np.sort(np.vstack((h.tri[:,[0,1]],h.tri[:,[1,2]],h.tri[:,[2,0]])),axis=1)
 r=_norm(p[e[:,0]]-p[e[:,1]])/_norm(h.ref[e[:,0]]-h.ref[e[:,1]])
 print('edge',np.percentile(r,[0,.5,5,95,99.5,100]).round(3))
def samples(h,frames,render=True):
 from draw import cam
 src=Frames('first')
 w,y=370,246
 img=Image.new('RGB',(4*w,y*len(frames)))
 for n,(f,(pts,old,joints)) in enumerate(zip(frames,poseat(h,frames))):
  print(f,end=' ');report(h,pts)
  if render:
   center=pts.mean(0)
   col=np.tile([205,147,108],(len(h.tri),1))
   A=src.poses(142,f)[9];R=A[:3,:3]@h.U
   ref=A[:3,:3]@h.center+A[:3,3]
   for i,angle in enumerate([(0,-.3,1.),(.1,1.,.01),(0,.4,-1.),None]):
    if angle is None:
     axis=cam[f-1,:3]-ref
     p=pts@R.T;c=center@R.T
    else:p=pts;c=center;axis=angle
    im=paint([(p,h.tri,col)],c,width=w,height=y,axis=axis,span=250,ss=2)
    ImageDraw.Draw(im).text((6,6),str(f),fill=(247,248,226),stroke_width=1,stroke_fill=(32,28,25))
    img.paste(im,(i*w,y*n))
 if render:img.save(out/'fingers.jpg',quality=96)
if __name__=='__main__':
 h=hand()
 samples(h,[960,970,980,985,995,1005,1015,1025])
