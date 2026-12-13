"""Frame-by-frame balance at the turn on the upper north slide.

The contact patch of the seated bather uses the lumbar, pelvis, thighs
and legs. All four chains and the launch stay registered to the original
pressure solve. The upper body unwinds on the way through the bend.
"""
import numpy as np
from hashlib import sha256
from riderweight import BODY,DETAIL,X,Y,Z,key,ease,weight,LAUNCH
from slowpull import basis,matrix,inverse,quaternion
from swanfall import write_curve,blend
from toboggan import _BONES,_rows
ANCHOR='Contact keys before unwinding'
MARK='Upper back and arms • turn at the foot'
def owner(ob):
 return ob.modifiers['Expression'].node_group
def original(rig):
 # All channels that can move a heel or seated contact point.
 lower=[rig.pose.bones[_BONES[k]].path_from_id("rotation_quaternion") for k in [0,1,10,11,12,17,18,19]]
 h=sha256()
 for c in rig.animation_data.action.fcurves:
  if c.data_path in lower+['location','rotation_quaternion']:
   h.update(_rows(c).astype('f').tobytes())
 return h.hexdigest()
def soft(f):
 # Roll and turn toward the low arm. Let the chest fall behind the
 # pelvis under the change of normal force, then flex over the thighs.
 return key(f,[
  (697.,0.,0.,0.),(701.3,4.4,-2.3,1.25),(705.2,-1.2,2.5,2.8),
  (709.12,4.8,3.1,-1.6),(711.6,7.,.3,-4.2),(713.25,4.6,-1.8,-2.5),
  (716.45,-2.5,-2.0,3.1),(718.1,-6.3,1.4,5.4),(719.72,-5.,4.4,4.5),
  (721.47,4.25,4.85,-.72),(722.65,6.48,2.4,-3.6),
  (724.32,1.3,-.5,-1.1),(725.625,0.,0.,0.)])
def changes(f,sk,q):
 def rotate(k,A,after=False):
  b=matrix(q[:,k])
  new=quaternion(b@A if after else A@b)
  q[:,k]=blend(q[:,k],new,w)
 w=weight(f,697.,700.14,723.4,725.625)
 for k,amount,delay in ((2,.54,-.17),(3,.46,.213)):
  p,t,r=soft(f-delay)
  rotate(k,X(p*amount)@Z(t*amount)@Y(r*amount))
 # Keep the gaze on the landing through one delayed nod. The secondary
 # response at the neck is in opposition to the upper chest.
 p,t,r=soft(f)
 nod,look,lean=key(f,[
  (697,0,0,0),(701.7,5.1,-4.16,-1.7),(705.3,-.89,-2.26,-.8),
  (709.91,-4.21,3.06,1.64),(713.17,4.74,6.2,3.17),
  (716.08,1.6,4.56,-1.33),(719.28,-5.82,-1.88,-2.84),
  (721.7,1.13,-4.63,-.27),(723.49,4.54,-2.8,2.2),(725.625,0,0,0)])
 for k,a in ((4,.433),(5,.567)):
  rotate(k,Z(a*(look-.84*t))@X(a*(nod-.73*p))@Y(a*(lean-.59*r)))
 # Wrist, elbow and clavicle move independently. Angles are in the local
 # anatomical planes of the underlying skeleton, in degrees.
 for s,j,keys in (
  (-1,14,[
   (697,0,0,0,0,0,0),(701.2,6,3,-6,-4,-7,2),(704.1,2,1,2,2,-2,0),
   (708.2,-2,4,9,5,9,4),(711.7,5,5,5,15,3,4),
   (714.8,2,-1,-4,9,-6,-1),(717.2,-6,2,-9,-6,-12,-3),
   (719.3,-12,3,1,-2,-7,-4),(721.4,-11,0,13,8,7,1),
   (723.2,-7,-3,10,15,13,3),(725.625,0,0,0,0,0,0)]),
  (1,7,[
   (697,0,0,0,0,0,0),(702,-2,-2,1,12,3,2),(706.2,6,3,-2,-3,-6,0),
   (709.7,3,6,-4,-5,-8,-1),(712.12,2,7,5,5,-3,-2),
   (714.67,13,9,8,15,7,5),(717.61,12,6,6,14,14,1),
   (719.47,-2,1,3,4,5,-4),(721.85,-7,-1,-9,-4,-8,-4),
   (723.4,1,-2,-5,1,-9,1),(725.625,0,0,0,0,0,0)])):
  swing,out,turn,bend,wrist,lift=key(f,keys)
  # Let the hand skim to the inside of the beaded edge as
  # the torso bends away from the lower arm.
  if s<0:
   out-=11.8*weight(f,697.7,700.8,702.61,706.07)
   swing+=2.8*weight(f,700.,702.8,704.37,707.03)
  else:
   out-=14.85*weight(f,706.4,709.41,712.28,714.47)
   swing+=4.24*weight(f,709.,710.57,713.09,715.81)
  bend=key(f-.37,keys)[3]
  wrist=key(f-.64,keys)[4]
  u,v,h=sk[j:j+3,1]-sk[j:j+3,0]
  upper=inverse(basis(u,v))
  lower=X(np.rad2deg(np.arccos(u@v/np.linalg.norm(u)/np.linalg.norm(v))))@upper
  hand=inverse(basis(h,-upper[1]))
  rotate(j-1,Y(-s*lift)@Z(-s*.26*swing))
  rotate(j,X(-swing)@Y(-s*out))
  rotate(j+1,inverse(lower)@X(-bend)@Z(s*.62*turn)@lower,True)
  rotate(j+2,inverse(hand)@Z(s*.38*turn)@X(-wrist)@Y(.42*s*wrist)@hand,True)
 return q
def apply(sc):
 body=sc.objects[BODY];rig=body.parent
 assert rig==sc.objects[DETAIL].parent and ANCHOR not in rig
 rig[ANCHOR]=original(rig)
 arm=rig.animation_data.action
 assert arm.users==1
 f=np.sort(np.r_[np.arange(697.,725.625+.01,.125),LAUNCH])
 bones=[rig.pose.bones[k] for k in _BONES]
 sk=np.asarray([[tuple(b.bone.head_local),tuple(b.bone.tail_local)] for b in bones])
 basis0=np.stack([np.array(b.bone.matrix_local.to_3x3()) for b in bones])
 groups=[[arm.fcurves.find(b.path_from_id('rotation_quaternion'),index=i) for i in range(4)] for b in bones]
 def read(t,curves):
  return np.stack([np.interp(t,*_rows(c).T) for c in curves],axis=1)
 raw=np.stack([read(f,g) for g in groups],axis=1)
 q=raw.copy();q[:,:,1:]=np.einsum('tjk,jik->tji',q[:,:,1:],basis0)
 new=changes(f,sk,q.copy())
 # Begin squinting when spray from the heel precedes the falling seat.
 # Natural blink length comes from this performer's own closure.
 delta=new-q;delta[:,:,1:]=np.einsum('tjk,jki->tji',delta[:,:,1:],basis0)
 change=[]
 for j in range(len(bones)):
  if np.max(abs(delta[:,j]))<1.e-7:continue
  v=raw[:,j]+delta[:,j]
  assert abs(delta[[0,-1],j]).max()<1.e-8
  assert np.min(np.sum(v[1:]*v[:-1],axis=1))>.935,(_BONES[j],'angular speed')
  for i,c in enumerate(groups[j]):write_curve(c,f,v[:,i])
  change.append(j)
 t=np.arange(719.,731.001,.125)
 for j in (21,22):
  early=t+1.541*ease(t,719.27,723.55)*ease(t,730.95,725.02)
  assert np.diff(early).min()>.062
  vals=read(early,groups[j])
  for i,c in enumerate(groups[j]):write_curve(c,t,vals[:,i])
  change.append(j)
 # Relax the extended fingers on the high side through the turn.
 g=owner(body)
 assert owner(sc.objects[DETAIL])==g
 for key0,poses in [('Right fingers',[(711.6,-.48),(715.,-.8),(717.87,.52),(720.18,.733),(722.99,-.16)]),
                   ('Left fingers',[(713.8,.216),(715.,.29),(717.93,-.69),(720.,-.85),(721.96,.66)])]:
  output=next(n for n in g.nodes if n.label==key0).outputs[0]
  curve=g.animation_data.action.fcurves.find(output.path_from_id('default_value'))
  for fr,v in poses:
   p=curve.keyframe_points.insert(fr,v)
   p.interpolation='BEZIER'
   p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
  curve.update()
 g.animation_data.action.update_tag();g.update_tag()
 arm.update_tag();rig.update_tag()
 rig[MARK]=' '.join(map(str,change))
 verify(sc)
 return len(change)*4+2
def verify(sc):
 rig=sc.objects[BODY].parent
 assert rig[ANCHOR]==original(rig)
 assert list(map(int,rig[MARK].split()))==[2,3,4,5,6,7,8,9,13,14,15,16,21,22]
 assert sc.objects[DETAIL].parent==rig
 return True
