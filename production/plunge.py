"""The first two jumps. Calculate each motion in the performer's own frame.

Airborne centre of mass is constrained, leaving the limbs free. After the
feet enter the legs fold under the decelerating trunk, toes above the bed.
The next swimmer opens into a straighter jump on the other side of the L.
"""
import numpy as np
from slowpull import X,Y,Z,matrix,quaternion,unit,inverse,move,xyz
from catchturn import arc,smooth,join,path,axes
from belay import scene_pose,weights,pose,mass,rewrite
from toboggan import _BONES,_rows
FIRST=(1.,122.)
LAST=(98.,230.)
TAKE=[23.152,156.24]
CONTACT=[43.32,176.32]
COVE=[ # arms in chest coordinates - reach, flexion, breadth, yaw, shrug, push, turn, tip, cant
 (6,  8, 19, 15,-21,0.,1.,  7, 13, -3),
 (13,-19,16,19,-24, -1,0, -31,-6,  3),
 (17.7,-32,27,23,-7,1,1,-17,-4,7),
 (20.1, -5,50,33,-14,2,4,-31,3,5),
 (23.6,66,44,31,-21,9,7,-38,4,3),
 (26.2,79,25,27,-28,12,9,-54,-6,-3),
 (30.,52,39,24,-34,7,15,-51,8,-5),
 (32.,38,58,23,-43,4,16,-38,8,-3),
 (35.2,26,47,38,-32,3,10,-32,5,7),
 (39.,21,27,55,-19,7,6,-66,1,4),
 (43.25,5,17,48,-21,6,1,-56,-7,5),
 (47.,-9,14,36,-11,1,-2,-35,-13,3),
 (49.,-13,19,42,-25,1,-2,-42,-14,1),
 (52.8,-8,26,63,-35,10,2,-44,-2,3),
 (56.,14,42,67,-41,10,7,-56,8,-7),
 (60.1,28,47,53,-42,6,11,-87,9,5),
 (66.,17,54,28,-38,2,8,-91,2,8),
 (70.,-2,67,24,-31,1,4,-77,2,4),
 (78.,-6,80,44,-44,4,2,-71,-3,1),
 (85.,4,81,42,-55,4,4,-64,-1,7)]
LAUNCH=[
 (8, 0, 27,21,-15,0,0,-3,4,6),
 (15,-26,15,18,-11,0,0,-15,-11,6),
 (18,-19,24,17,-19,0,1,-22,-13,2),
 (21,26,53,25,-12,6,7,-22,2,5),
 (25.9,108,36,24,-23,16,9,-31,-3,-5),
 (29.,144,19,19,-36,18,7,-26,-5,-9),
 (32.8,155,16,23,-43,15,5,-32,0,-5),
 (37.,131,12,46,-29,12,7,-44,12,-2),
 (41.8,79,15,56,-25,9,6,-56,4,-2),
 (46.3,21,13,41,-13,2,1,-61,-6,4),
 (49.,3,28,29,-21,1,2,-42,-7,2),
 (53.,17,32,52,-35,11,5,-57,-4,2),
 (58.,40,42,49,-38,8,10,-74,9,5),
 (64.,18,58,25,-41,5,9,-63,3,5),
 (73.,-7,66,30,-24,2,5,-80,3,1),
 (83., 4,79,36,-32,3,3,-71,2,1)]
def arm(k,f,s,b,q):
 j=7 if s>0 else 14
 A,B,H,T,L=axes(b,j)
 # One elbow leads into the tuck. The other catches the resistance of
 # the water first. The opposite bias is used on the second board.
 offset=path(f,[(9.,.49),(17.,.29),(23.,-.30),(31.,.52),
   (41.,.87),(48.,.66),(53.,-.499),(61.,-1.25),(67.,.844),(83.,1.86)],.82)[0]
 t=f+s*offset*(-1 if k else 1)
 up,curl,wide,swivel,shrug,protract,spin,tip,dev=path(t,COVE if not k else LAUNCH,.61)
 twist=path(f,[(6.,0.),(14.,-4.),(19.,7.),(26.,3.),(33.,-3.),(41.,7.),
           (46.,4.),(51.,-6.),(58.,6.),(63.,7.),(76.,-6.),(88.,-1.)],.41)[0]*s
 up+=twist*(.926 if not k else 1.46)
 if k and s<0:up-=42.*arc(f,23.,30.,33.6,41.)
 curl-=twist*.91
 wide+=twist*.62;shrug+=twist*.34
 spin-=twist*1.11
 wide+=9.8*arc(f,4.,8.,10.,13.7)
 wide+=11.3*arc(f,16.,18.7,20.3,22.8)
 if not k:
  wide+=(17.7 if s>0 else 8.1)*arc(f,26.,30.8,33.46,36.8)
  swivel+=7.7*arc(f,26.,30.7,33.,36.)
 collar=Z(-s*protract)@Y(-s*shrug)
 upper=X(-up)@Y(-s*wide)@Z(s*swivel)@A
 fore=A.T@X(-curl)@Z(.38*s*spin)@B
 hand=B.T@Z(s*.62*spin)@X(-tip)@Y(s*dev)@H
 w=arc(f,3.46,13.75,68.13,86.533)
 for i,m in enumerate((collar,upper,fore,hand)):
  q[:,j-1+i]=join(q[:,j-1+i],m,w)

def legs(k,f,s,b,q):
 j=10 if s>0 else 17
 _,_,_,A,B=axes(b,j-3)
 # Separate the soles in depth on entry, then fold the legs to arrest
 # the downward momentum. A kick starts as the head rises to the air.
 lag=path(f,[(21.,0.),(24.,.27),(31.,.645),(39.,-.29),(43.,.04),(49.,.782),
        (55.,.52),(61.,1.11),(67.,1.95),(76.,.77),(82.,-.31)],.69)[0]
 t=f+s*lag*(-1 if k else 1)
 hip,knee,out,point,spin=path(t,[
 (23.,7.,14.,4.,33.,3.),(25.,21.,24.,6.,36.,1.),
 (28.,53.,67.,9.,23.,1.),(31.65,92.,117.,11.,11.,6.),
 (33.22,91.,127.,9.,9.,7.),(36.11,52.,78.,8.,13.,8.),
 (39.63,15.,18.,6.,25.,4.),(43.13,5.,9.,5.,29.,2.),
 (45.4,7.,12.,6.,27.,1.),(48.71,31.,49.,8.,19.,3.),
 (52.5,78.,107.,14.,8.,11.),(54.63,91.,128.,16.,5.,12.),
 (57.,88.,127.,17.,4.,14.),(60.,69.,111.,14.,3.,10.),
 (64.,36.,51.,16.,19.,8.),(68.,18.,36.,14.,25.,6.),
 (75.,31.,54.,11.,8.,5.),(81.,39.,63.,11.,10.,12.)] if not k else [
 (23.,7.,14.,5.,33.,5.),(26.,2.,29.,5.,39.,4.),
 (30.,-3.,35.,7.,42.,-2.),(35.,-1.,22.,8.,44.,-2.),
 (39.,4.,13.,6.,35.,-2.),(43.2,9.,12.,4.,28.,2.),
 (46.,9.,14.,5.,29.,1.),(48.6,21.,31.,6.,19.,2.),
 (52.,63.,87.,9.,9.,12.),(55.,81.,105.,16.,2.,5.),
 (58.,80.,110.,16.,3.,11.),(62.,64.,96.,12.,7.,15.),
 (67.,28.,42.,12.,25.,6.),(71.,11.,22.,9.,19.,9.),
 (80.,36.,53.,12.,11.,8.)],.37)
 n=path(f,[(22.,0.),(26.,2.),(32.,8.),(39.,4.),(43.,6.),(49.,4.),
    (54.,-2.),(57.,-5.),(61.,-6.),(67.,-9.),(72.,6.),(81.,0.)],.67)[0]*s
 if k:n*=-.769
 hip+=n
 knee+=n*.71
 point-=n*.94
 if not k:
  hip+=10.45*arc(f,57.,61.1,63.,66.)
  knee+=9.08*arc(f,57.,61.,63.,67.)
  point-=6.78*arc(f,57.,61.,63.,66.)
 # Proximal rotation uses the skinned leg's rest axis. The ankle leaves
 # its prone swimming position as the kick straightens.
 thigh=Y(-s*out)@X(-hip)@Z(s*spin)@A
 calf=A.T@X(knee)@B
 ankle=B.T@Z(s*(2.5+n*.41))@X(point)@Y(s*(.85+.207*n))
 w=arc(f,23.38,27.,67.48,86.29)
 for i,m in enumerate((thigh,calf,ankle)):
  q[:,j+i]=join(q[:,j+i],m,w)

def motion(tag,f,sk,loc,rootq,local,notes=None):
 k=int(tag=='launch')
 t=f-133.*k
 old,mat=scene_pose(sk,local,rootq,loc)
 c0=mass(sk,old,mat)[0]
 q=local.copy()
 # Gaze tracks the water ahead, folds with the torso and levels as
 # the chin crosses back through the surface.
 cant,yaw,pitch,chin=path(t,[(3.,0.,0.,0.,0.),(12.,2.,1.,0.,1.),
 (18.,-3.4,-4.,-1.,-2.),(23.,-1.7,-2.,.6,-2.),(28.,1.3,4.7,3.,-3.),
 (32.,2.1,7.3,5.,-3.7),(37.,1.,4.4,1.,-1.),(41.,-1.,1.1,-2.,1.4),
 (45.,-2.,-1.,-1.,3.5),(49.,-5.,-7.,2.,-1.8),(54.,-4.,-11.,8.,-5.8),
 (58.,-1.,-9.,6.,-4.),(62.,2.1,-3.,3.,1.9),(66.,5.,6.,-2.,4.),
 (73.,-3.,12.,-3.,3.),(80.,-2.,5.,-.5,.8),(90.,0.,0.,0.,0.)],.56)
 if k:
  cant*=-1.24;yaw*=-1.11
  pitch-=18.*arc(t,23.48,30.34,33.6,41.18);chin+=13.*arc(t,24.4,30.64,32.95,39.44)
 # Avoid moving the planted feet.
 a=arc(t,23.38,27.,72.,86.67)
 r=join(rootq,matrix(rootq)@Z(yaw*.67)@Y(cant*.61)@X(pitch*.36),a)
 w=arc(t,3.16,13.4,74.,89.2)
 for j,qm in [(1,.29),(2,.33),(3,.38)]:
  q[:,j]=join(q[:,j],Z(yaw*qm*.49)@Y(cant*qm*.543)@X(pitch*qm*.71)@matrix(local[:,j]),w)
 for j,v in [(4,.42),(5,.58)]:
  q[:,j]=join(q[:,j],Z(-.35*yaw*v)@X(chin*v)@Y(-cant*.55*v)@matrix(local[:,j]),w)
 # Tension before going under. A brief hard blink is driven by the lid
 # bones independently of the brow and head turn.
 activity=arc(t,42.7,46.7,59.4+k*1.9,64.4+k*1.96)
 for j in (21,22):
  q[:,j]=join(q[:,j],X(np.full(len(f),24.7 if j==21 else -8.9)),activity)
 b=sk[:,1]-sk[:,0]
 for s in (1.,-1.):
  arm(k,t,s,b,q);legs(k,t,s,b,q)
 # Part the hands laterally as the elbows turn under the first breaststroke.
 # Rotating the humerus in the frame of the shoulder avoids stretching the arm.
 pp,rot=pose(sk,q)
 arm_axis=unit(pp[:,7]-pp[:,14])
 for j,side in ((7,1.),(14,-1.)):
  hand=pp[:,j+2]-pp[:,j]
  k1=unit(np.cross(hand,arm_axis*side))
  w=arc(t,76.7,82.65,90.6,97.0) if not k else arc(t,80.8,85.42,94.,97.)
  sep=16.7 if not k else 18.29+10.71*arc(t,82.8,86.73,89.84,93.2)
  w*=np.pi/180.*sep
  # Rodrigues' formula
  K=np.zeros_like(rot[:,0])
  for h in range(3):
   K[:,(h+2)%3,(h+1)%3]=k1[:,h];K[:,(h+1)%3,(h+2)%3]=-k1[:,h]
  A=np.eye(3)+np.sin(w)[:,None,None]*K+(1.-np.cos(w))[:,None,None]*(K@K)
  test=inverse(rot[:,j-1])@A@rot[:,j]
  q[:,j]=join(q[:,j],test,(w!=0.).astype(float))
 # Integrate between the release and a foot-weighted arrival. The
 # surface displacement starts only once the toes have met the water.
 offset=weights(sk,q,r)
 release=TAKE[k];end=CONTACT[k]
 h=(f-release)/24.;flight=(end-release)/24.
 interp=lambda a,v:np.array([np.interp(a,f,y) for y in v.T])
 p0=interp(release,loc+offset)
 p1=interp(end,c0)
 velocity=(p1-p0)/flight+np.array([0.,0.,4.9045*flight])
 air=p0+velocity[None,:]*h[:,None]+xyz(0.,0.,-4.9045*h*h)
 floatup=path(t,[(41.,0.),(44.,0.),(46.,.007),(49.,.016),
       (51.2,.076),(54.7,.233),(57.58,.255),(60.,.161),(62.41,.082),(64.1,.054),
       (66.,.036),(69.,.012),(72.,0.)] if not k else [
       (41.,0.),(44.,0.),(48.,.03),(51.4,.133),(55.9,.307),
       (59.,.323),(62.,.21),(66.,.089),(70.,.029),(76.,0.)],.57)[0]
 # One lands at a slight diagonal. Preserve the outgoing wake position.
 slip,y=path(t,[(40.,0.,0.),(43.,0.,0.),(48.,-.011,.012),
      (54.,-.047,.049),(60.,-.028,.072),(66.,-.003,.053),
      (74.,.021,.018),(84.,0.,0.)],.79)
 coast=c0+move(matrix(rootq),xyz(slip*(1.-1.6*k),-y,-floatup))
 fly=arc(f,release-1.344,release+.148,end+.18,end+2.74)
 trajectory=coast+(air-coast)*fly[:,None]
 strength=arc(f,release-1.87,release-.12,release+46.,release+63.)
 x=loc+strength[:,None]*(trajectory-offset-loc)
 if notes is not None:notes.update(c0=c0,mass=x+offset,release=p0,air=air,p1=p1,velocity=velocity)
 return x,r,q
def fitted(body,tag):
 j=int(tag=='launch')
 rig=body.parent
 action=rig.animation_data.action
 assert action.users==1
 first,last=FIRST[j],LAST[j]
 groups={}
 for c in action.fcurves:groups.setdefault(c.data_path,[]).append(c)
 t=_rows(groups['location'][0])[:,0]
 # Add every actor's original knot in the interval, including subframe
 # keys. No new key may change interpolation outside its two bounds.
 f=np.unique(np.r_[np.arange(first,last+.001,.25),np.arange(TAKE[j]-.7,TAKE[j]+2.,.125),t[(t>first)&(t<last)]]).astype('f')
 f=np.unique(f).astype(float)
 f=f[np.r_[True,np.diff(f)>.015]]
 f[0]=first;f[-1]=last
 def read(path,prop):
  if path not in groups:return np.broadcast_to(np.array(prop),(len(f),len(prop))).copy()
  keys=sorted(groups[path],key=lambda c:c.array_index)
  assert len(keys)==len(prop) and all(not c.modifiers for c in keys)
  return np.array([[c.evaluate(float(t)) for t in f] for c in keys]).T
 def write(path,a,b):
  if np.max(abs(a-b))<1.e-7:return 0
  assert np.max(abs(a[[0,-1]]-b[[0,-1]]))<1.e-7
  if a.shape[-1]==4:
   assert np.min(np.sum(unit(b[:-1])*unit(b[1:]),axis=-1))>.87,path
  for c in groups[path]:rewrite(c,f,b[:,c.array_index])
  return len(groups[path])
 x=read('location',rig.location);r=read('rotation_quaternion',rig.rotation_quaternion)
 bones=[rig.pose.bones[a] for a in _BONES]
 paths=[p.path_from_id('rotation_quaternion') for p in bones]
 sk=np.array([[tuple(pb.bone.head_local),tuple(pb.bone.tail_local)] for pb in bones])
 rest=np.stack([np.array(pb.bone.matrix_local.to_3x3()) for pb in bones])
 raw=np.stack([read(path,pb.rotation_quaternion) for path,pb in zip(paths,bones)],axis=1)
 q=raw.copy()
 q[:,:,1:]=np.einsum('tjk,jik->tji',raw[:,:,1:],rest)
 notes={}
 p,R,Q=motion(tag,f,sk,x,r,q,notes)
 n=write('location',x,p)+write('rotation_quaternion',r,R)
 for i,path in enumerate(paths):
  d=Q[:,i]-q[:,i]
  d[:,1:]=d[:,1:]@rest[i]
  n+=write(path,raw[:,i],raw[:,i]+d)
 assert np.isfinite(p).all()
 action.update_tag();rig.update_tag()
 body['The first two jumps']='The trunk meets the same ballistic constraint as the hands and feet. The legs fold to keep the kicking heels above the pool bed.'
 return {'actor':tag,'curves':n,'keys':len(f),'velocity':notes['velocity']}
def apply(sc):
 return [fitted(sc.objects['Jump into the plunge  ·  '+str(k+441)],tag) for k,tag in enumerate(['cove','launch'])]
