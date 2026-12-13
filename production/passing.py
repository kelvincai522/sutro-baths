"""An exchange between two visitors on the narrow walk. Local armature animation and cloth response."""
from pathlib import Path
import json
import numpy as np
import perch as P
from passmarks import MARK_83,MARK_449
import footboard as B
from perch import (_x as X, _y as Y, _z as Z, _unit as unit, _norm as length,
                   _mv as move, _transpose as T, _dot as dot, _xyz as xyz,
                   _basis as basis, _path as path, _arc as arc, _pulse as pulse,
                   _ramp as ramp, _rotation as matrix)
TAG='Along the dividers'
NEAR=(622,623,614,615,609)
SUPPORT=(610,611,620,621,613,618,619,624,629,605,612,617,616)
NAMES={r['seed']:r for r in json.loads((Path(__file__).parent/'geometry'/'perf'/'planks.json').read_text())['people']}
TIMES={622:(1004,1030,1116,1145),623:(1004,1030,1133,1185),
       614:(1093,1128,1220,1245),615:(1093,1121,1225,1245),609:(1167,1208,1329,1371)}
OPTICS={
 (622,23):(-.133,-.096,-.078,.937,-1.581),(622,24):(.135,-.064,-.108,.685,-3.386),
 (623,23):(-.075,-.074,-.117,.623,-1.583),(623,24):(.079,-.022,-.089,.979,-3.506),
 (609,23):(-.014,.035,.777,.613,-3.324),(609,24):(.107,-.041,-.622,1.057,-4.321),
 (614,23):(.446,-4.587,-.911,.883,-1.209),(614,24):(-.344,-4.599,-.305,.665,-2.536),
 (615,23):(.871,.941,-.565,1.292,-.862),(615,24):(-1.014,.926,-.261,.392,-2.523)}
def opt(p,j):
 v=np.array(OPTICS[p.k,j])
 return v[:3]*.001,Z(v[3])@X(-v[4])
def eyes(p):
 q,r=p.pose()
 return B._world(p,.5*(q[:,23]+q[:,24])+move(r[:,5],.5*(opt(p,23)[0]+opt(p,24)[0])))
def init(p):
 p._loc=p.loc.copy()
 p._scale=p.scale.copy()
 p.socket={}
 p.weight=arc(p.f,*TIMES[p.k])
 p.start=p.q.copy()
def carry(p,rows):
 # Pivot the weight between the two planted ankles. Breath reaches the
 # upper chest before the folds at the shoulders settle.
 p.feet(rows)
 for j in (12,19):
  q=p.pose()[0]
  p.audit['sole '+str(j)]=length(B._world(p,q[:,j])-(p._loc+move(p.root,p.oldp[:,j]*p._scale)))
def lean(p,rows):
 for j,h,a,b,lag in ((1,.25,.43,.411,0.),(2,.411,.338,.352,.716),(3,.339,.232,.237,1.26)):
  u,v,t=path(p.f-lag,rows)
  p.set(j,Z(h*u)@X(a*v)@Y(b*t)@matrix(p.q[:,j]),p.weight)
def look(p,target,rows,delay,talk=(),blinks=()):
 # The fixation shifts before the neck reaches its new angle.
 f=p.f
 w=p.weight
 q,r=p.pose()
 aim=unit(target-B._world(p,q[:,5]))
 old=np.column_stack([np.interp(f-delay,f,y) for y in aim.T])
 h,v=P._azimuth(move(T(r[:,3]),move(T(p.root),old)/p.scale))
 roll,nod,pan=path(f,rows)
 local=Z(np.clip(.816*h+pan,-58.,61.))@X(-np.clip(.812*v+nod,-34.,32.))@Y(roll)
 neck=matrix(P._mix(np.tile([1.,0.,0.,0.],(len(f),1)),local,.448))
 p.set(4,neck,w)
 p.set(5,T(neck)@local,w)
 q,r=p.pose()
 sight=0.
 for j in (23,24):
  c,axis=opt(p,j)
  u,v=P._azimuth(move(T(r[:,5]),B._local(p,target)-q[:,j])-c)
  p.audit['raw eye '+str(j)]=xyz(u,v,0.)
  pitch=np.clip(v,-17.4,14.)
  p.set(j,Z(np.clip(u,-23.5,23.5))@X(-pitch)@T(axis),w)
  p.socket[j]=(c-move(matrix(p.q[:,j]),c))*w[:,None]
  sight+=.5*pitch
 p.audit['target']=target
 blink=np.clip(np.rad2deg(2.*np.arcsin(np.clip(p.q[:,21,1],-.5,.5)))/24.,0.,1.)
 extra=np.zeros_like(f)
 for t in blinks:extra=np.maximum(extra,arc(f,t-1.83,t,t+.75,t+3.814))
 close=np.maximum(0.,extra-blink)
 follow=(1.-np.maximum(blink,extra))*np.clip(-.403*sight,-3.2,6.1)
 p.set(21,X(follow+24.71*close)@matrix(p.q[:,21]),w)
 p.set(22,X(.17*follow-8.62*close)@matrix(p.q[:,22]),w)
 if talk:
  jaw=sum(angle*pulse(f,center,span) for center,span,angle in talk)
  p.set(20,X(jaw),w)
def relay(p,first,last,times):
 original=first.copy()
 for pt,a,b in last:
  original=B._sightline(p,original,pt,ramp(p.f,a,b))
 return original
def still(p,xyz):return np.broadcast_to(xyz,p.loc.shape)
def reaches(p):
 # Her left wrist settles over the upper rail. The two points of
 # contact lie just to the right of the enameled temperature board.
 f=p.f
 side=1
 j=7
 idx=B.WOMAN
 ax=B._palm_axes(idx,side)
 _,dy,dz,sw,tilt,roll=B._GRIPS[idx,side]
 goal=still(p,(36.377,68.472+dy,2.092+dz)).copy()
 clear=arc(f,1004.,1017.,1025.,1044.)+arc(f,1145.,1156.,1161.,1185.)
 # Shorten the reach before dropping the last few centimetres.
 up=arc(f,1003.,1016.,1028.,1044.)+arc(f,1145.,1154.,1167.,1183.)
 high=arc(f,1004.,1013.,1021.,1035.)+arc(f,1151.,1161.,1172.,1183.)
 goal[:,2]+=.171*up
 goal[:,1]+=.133*high
 hand=B._orientation(side,sw,tilt,roll)@ax.T
 blend=arc(f,1005.,1023.,1159.,1181.)
 q,r=p.pose()
 collar=p.links[j-1]
 clav=r[:,3]@Z(-7.3-.9*clear)@Y(8.07-5.78*ramp(f,1062.,1078.)+1.18*pulse(f,1083.,6.4)-2.87*clear)
 disp=B._local(p,goal)-q[:,j-1]-move(clav,collar)
 start,end=p.lengths[j:j+2]
 p.audit['reach span']=length(disp)-start-end
 disp=unit(disp)*np.clip(length(disp),.073,start+end-.002)[:,None]
 a,b=P._hinge(start,end,disp,xyz(.636,.81,-.48))
 A,C,D=P._neutral(p.links,j)
 upper=basis(a,b)@A
 elbow=basis(b,-a)
 raw=T(p.root)@hand
 rel=T(elbow)@raw@D.T
 spin=np.degrees(np.unwrap(np.arctan2(rel[:,1,0]-rel[:,0,1],rel[:,0,0]+rel[:,1,1])))
 spin-=360.*np.round(np.median(spin)/360.)
 lower=elbow@Z(np.clip(.68*spin,-87.,87.))@C
 p.set(j-1,T(r[:,3])@clav,blend)
 p.set(j,T(clav)@upper,blend)
 p.set(j+1,T(upper)@lower,blend)
 p.set(j+2,T(lower)@raw,blend)
 p.audit['grip']=goal
 p.audit['bend']=np.degrees(np.arccos(np.clip(dot(unit(b),move(raw,ax[:,0])),-1.,1.)))
def first(p):
 f=p.f
 carry(p,[(1004,0,0,0,0,0),(1045,-19.,1.,-8.,2.,-1.62),(1068,-33.,-8.,-16.,-3.54,-2.3),(1077,-17.,-4.,-9.,-2.3,-.28),(1088,17.2,1.,-10.,1.42,2.1),(1108,25.4,3.,-15.,3.61,1.74),(1145,0,0,0,0,0)])
 lean(p,[(1024,-7.,4.,-4.),(1065.,-17.,7.3,-5.1),(1075,-12.,4.3,-2.18),(1083,-5.,1.,1.45),(1090,-13.,-2.,1.47),(1106,-17.,2.11,-2.78),(1120,-1.,1.,.51)])
 # A hand comes further out on the last two syllables, recoils and drops.
 g=arc(f,1055.,1071.,1081.,1101.)
 t=pulse(f,1076.39,3.15)+.47*pulse(f,1082.86,2.74)
 p.set(13,Z(3.074*g+2.34*t)@Y(3.97*g+1.61*t)@matrix(p.q[:,13]))
 p.set(14,X(-5.27*g-4.6*t)@Y(3.14*g+1.47*t)@matrix(p.q[:,14]))
 p.set(15,X(2.19*t-1.52*g)@matrix(p.q[:,15]))
 p.set(16,Y(-21.7*g-6.5*t)@Z(-5.8*t)@matrix(p.q[:,16]))
 a=arc(f,1032.,1065.,1081.,1117.)
 p.set(6,Z(2.76*a)@Y(2.35*a)@matrix(p.q[:,6]))
 p.set(7,X(3.78*a)@Y(-1.76*a)@matrix(p.q[:,7]))
def second(p):
 f=p.f
 carry(p,[(1004.,0.,0.,0.,0.,0.),(1037.,16.,7.,-9.,2.,1.56),(1063.,29.,9.,-13.,3.,1.61),(1076.,31.3,4.7,-16.,4.3,2.6),(1084.,19.,3.,-10.1,1.78,.49),(1094.,-8.,-6.,-12.,-2.4,-1.61),(1104.,-27.,-7.,-18.,-6.2,-2.78),(1130.,-14.,-3.,-9.74,-3.52,-.86),(1185.,0.,0.,0.,0.,0.)])
 lean(p,[(1019.,13.,7.,.6),(1059.,19.,8.9,2.7),(1070.,16.1,10.4,5.12),(1080.,11.9,6.1,3.),(1089.,-7.3,2.6,-1.3),(1097.,-16.,7.2,-4.3),(1107.,-18.6,12.3,-5.55),(1149.,-9.2,6.,-2.97)])
 # At the end of the gesture she settles and continues to watch
 # the landing. Don't repeat the old salute as both hands drop.
 hold=arc(f,1119.,1126.,1176.,1185.)
 index=np.searchsorted(f,1118.)
 for j in (6,7,8,9,13,14,15,16):
  p.set(j,matrix(p.q[index,j]),hold)
 reaches(p)
 # The other forearm unclasps. The wrist is free and stays on the
 # inside of the rail as she turns to follow the rider.
 a=arc(f,1013.,1042.,1134.,1164.)
 b=arc(f,1081.,1094.,1104.,1133.)
 p.set(13,Y(1.44*a+2.41*b)@Z(1.7*a-2.9*b)@matrix(p.q[:,13]))
 p.set(14,X(7.49*a-3.61*b+7.1*hold)@Y(9.41*a+2.04*b)@Z(-2.11*a)@matrix(p.q[:,14]))
 p.set(15,X(6.9*a-8.6*b)@Z(-4.51*a)@matrix(p.q[:,15]))
 p.set(16,Y(-10.6*a+2.6*b)@matrix(p.q[:,16]))
def exchange(a,b):
 first(a);second(b)
 for _ in range(3):
  one,two=eyes(a),eyes(b)
  # The listener sees the rider first. Her companion follows a few
  # frames later. The distant glances break independently.
  target=path(a.f,MARK_83).T
  x=B._sightline(a,two,target,ramp(a.f,1083.2,1089.4))
  glance=still(b,(35.57,64.58,1.56))
  y=B._sightline(b,one,glance,ramp(b.f,1077.9,1090.))
  y=B._sightline(b,y,target,ramp(b.f,1090.,1100.8))
  for p in (a,b):
   p.q[:,[4,5,20,21,22,23,24]]=p.start[:,[4,5,20,21,22,23,24]]
  look(a,x,[(1058.,-4.,-2.,1.),(1072.,-6.1,1.87,-2.3),(1078.,-4.6,-1.32,1.61),(1086.,2.1,1.,2.76),(1098.,-3.4,2.1,-4.01),(1128.,-.24,-3.,1.)],1.92,
      [(1071.29,2.1,2.88),(1075.77,1.9,4.84),(1080.3,2.05,3.27),(1085.,1.74,1.63)])
  look(b,y,[(1046.,2.,-1.,1.),(1063.,4.,2.1,3.4),(1074.,7.,-1.2,2.97),(1078.,5.87,2.41,-.4),(1085.,-.8,.71,2.78),(1091.,-4.78,-.83,-1.7),(1103.,-.62,-2.78,2.6),(1132.,1.1,1.,-1.)],2.1,[(1094.,2.73,2.88)],(1084.81,))

GRIP='On the rail • left hand'
LABELS=('Resting on enamel','Pressure on enamel','Wet palm','Fingers ready')
def pressure(p,objects):
 from types import SimpleNamespace
 # The same size of iron pipe runs along the three narrow dividers.
 # Apply the measured grip in the local palm frame of this visitor.
 g=P._geo(GRIP)
 local=P._node(g,'GeometryNodeInputPosition',(-1298,336)).outputs[0]
 base=P._named(g,(-1298,708),LABELS[0])
 pivot=P._vec(g,(-997,689),'SUBTRACT',base,local)
 bend=P._named(g,(-1298,92),LABELS[1])
 load=B._animate_value(g,'Finger pressure',(-1309,-215),[(1023,.08),(1047,.48),(1055,.32),(1067,.71),(1078,.81),(1087,.46),(1099,.23),(1110,.67),(1129,.52),(1147,.09)])
 press=P._vec(g,(-970,161),'SCALE',bend,load)
 gain=P._named(g,(-992,-231),LABELS[2],False)
 time=B._animate_value(g,'Settle over the rail',(-958,-481),[(1007.,0.),(1021.,1.),(1157.,1.),(1179.,0.)])
 w=P._math(g,(-687,-164),'MULTIPLY',gain,time)
 opener=P._named(g,(-1215,-754),LABELS[3])
 release=B._animate_value(g,'Opening the fingers',(-956,-811),[(1002.,1.),(1042.,1.),(1047.,0.),(1141.,0.),(1147.,1.),(1187.,1.)])
 loose=P._vec(g,(-687,-711),'SCALE',opener,release)
 change=P._vec(g,(-747,481),'ADD',pivot,press)
 off=P._vec(g,(-526,474),'ADD',change,loose)
 P._finish_geo(g,P._vec(g,(-188,403),'SCALE',off,w),102)
 info=SimpleNamespace(k=B.WOMAN,sk=p.sk,root=p.root,oldr=p.oldr)
 for obj in objects:
  if obj.data.users>1:obj.data=obj.data.copy()
  fields=B._hand_fields(info,obj)
  for name,field in zip(LABELS,(*fields[:2],np.maximum(0.,fields[2]),fields[3])):P._attr(obj,name,field)
  obj.data.update();P._before_rig(obj,g)
def bakeslice(p):
 # Resample only the active performance. Retain the source key times on
 # both sides of it, in particular the transition to the last long shot.
 import bpy
 action=p.rig.animation_data.action
 def write(path,old,new):
  axes=np.flatnonzero(np.max(abs(new-old),axis=0)>.0000009)
  if not len(axes):return 0
  assert np.max(abs(new[[0,-1]]-old[[0,-1]]))<1.1e-5,(p.k,path,np.max(abs(new[[0,-1]]-old[[0,-1]])))
  new[[0,-1]]=old[[0,-1]]
  if new.shape[1]==4:assert np.min(dot(new[1:],new[:-1]))>.962,(p.k,path)
  if path not in p.channels:
   axes=np.arange(old.shape[1])
   p.channels[path]={i:action.fcurves.new(path,index=i) for i in axes}
  for i in axes:
   c=p.channels[path][i];keys=c.keyframe_points
   rows=np.column_stack([p.f,new[:,i]]).astype('f')
   if len(keys):
    assert all(k.interpolation=='LINEAR' for k in keys),(p.k,path)
    v=P._keys(c)
    rows=np.vstack([v[v[:,0]<p.f[0]-.01],rows,v[v[:,0]>p.f[-1]+.01]])
    keys.clear()
   assert np.all(np.diff(rows[:,0])>.008) and np.all(np.isfinite(rows))
   keys.add(len(rows))
   keys.foreach_set('co',rows.ravel())
   mode=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
   keys.foreach_set('interpolation',np.full(len(rows),mode,'i'));c.update()
   assert len(keys)==len(rows)
  return int(len(axes))
 n=write('location',p._loc,p.loc)
 d=p.q-p.orig
 d[:,:,1:]=np.einsum('bji,tbj->tbi',p.rest,d[:,:,1:])
 for i,key in enumerate(p.paths):
  n+=write(key,p.raw[:,i],p.raw[:,i]+d[:,i])
 for j,offset in p.socket.items():
  eye=p.rig.pose.bones[P.BONES[j]]
  key=eye.path_from_id('location')
  assert key not in p.channels and max(abs(v) for v in eye.location)<1.e-7
  n+=write(key,np.zeros_like(offset),offset@p.rest[j])
 action.update_tag();p.rig.update_tag()
 action[TAG]=n
 return n
def play(sc,pair,fun):
 lo=min(TIMES[k][0] for k in pair)-2.
 hi=max(TIMES[k][-1] for k in pair)+2.
 f=np.arange(lo,hi+.02,.25)
 cast=[B._sample(sc.objects[NAMES[k]['name']],k,f) for k in pair]
 for p in cast:init(p)
 fun(*cast)
 mark={}
 for p in cast:
  if p.k==623:pressure(p,[sc.objects[NAMES[p.k]['name']],sc.objects['Bathers at the rail • 623']])
  n=bakeslice(p);mark[p.k]=n
  print('On the walk',p.k,len(f),n,flush=True)
 return mark
def poolside(a,b):
 # Two bathers a divider farther on. The listener tilts in for
 # the last word and glances over the opposite shoulder at the pool.
 carry(a,[(1093,0,0,0,0,0),(1121,17.,6.,-10.,3.67,1.77),(1138,25.,2.,-12.,6.19,2.17),
          (1153,12.,3.,-8.,2.6,.8),(1171,-13.,11.,-12.,-4.3,-2.1),(1183,-19.,14.,-13.,-4.08,-2.1),
          (1203,13.,9.,-9.6,2.43,1.3),(1223,8.6,6.,-4.5,1.64,.89),(1245,0.,0.,0.,0.,0.)])
 lean(a,[(1102.,-3.,.77,1.),(1132.,4.35,1.2,1.26),(1140.,7.19,-.73,2.8),
         (1154.,12.7,1.32,-1.3),(1163.,5.,4.36,-2.65),(1175.,-3.5,5.63,-.4),
         (1191.,8.,1.9,2.13),(1201.,14.6,4.83,5.4),(1229.,4.6,-1.6,.81)])
 carry(b,[(1093,0,0,0,0,0),(1122,-20.,4.,-14.,-3.82,-2.41),(1136,-13.,7.,-8.9,-2.83,-1.52),
          (1151,14.,12.,-11.8,2.49,1.88),(1167,21.1,8.,-12.3,4.41,1.64),(1185,3.,5.,-5.45,.51,.36),
          (1204,-23.,8.,-13.,-4.57,-2.23),(1227,-18.,6.,-9.,-2.96,-1.82),(1245,0.,0.,0.,0.,0.)])
 lean(b,[(1110.,2.,-1.14,1.),(1136.,-5.1,1.93,-1.6),(1147.,-.27,3.2,2.8),
         (1163.,21.,4.5,5.32),(1178.,23.,4.,3.75),(1189.,15.,.72,1.8),
         (1200.,-5.4,1.62,-4.1),(1216.,-11.54,1.34,-5.13),(1232.,-.788,3.,0.)])
 f=a.f
 h=pulse(f,1140.,5.88)+.467*pulse(f,1147.73,4.4)
 s=arc(f,1155.,1167.,1174.,1191.)
 a.set(6,Y(-4.34*h-1.24*s)@Z(-2.88*h)@matrix(a.q[:,6]))
 a.set(7,Y(-5.17*h-.51*s)@X(4.17*h)@matrix(a.q[:,7]))
 a.set(9,Z(9.43*h)@Y(11.78*h)@matrix(a.q[:,9]))
 a.set(13,Z(.27*h+.71*s)@Y(.62*h+3.41*s)@matrix(a.q[:,13]))
 u=pulse(f,1165.72,6.27)+.558*pulse(f,1171.15,3.81)
 v=arc(f,1131.,1139.,1147.,1157.)
 t=arc(f,1160.,1173.,1181.,1199.)
 b.set(13,Y(4.28*t+2.63*v)@Z(2.9*u)@matrix(b.q[:,13]))
 b.set(14,Y(5.11*u+3.58*v)@X(-2.89*u)@matrix(b.q[:,14]))
 b.set(16,Z(-7.46*u)@Y(13.61*u+3.72*t)@matrix(b.q[:,16]))
 b.set(6,Y(-2.84*s-1.62*v)@matrix(b.q[:,6]))
 b.set(7,Y(-3.99*t)@X(2.47*v)@matrix(b.q[:,7]))
 # The right hand skims over the brass as she turns to the pool.
 # Raise at the humerus, then draw back at the end of the thought.
 _,r=b.pose()
 upper=b.root@r[:,13]
 t=arc(f,1145.,1162.,1172.,1183.)-.24*arc(f,1180.,1186.,1189.,1195.)
 b.set(14,T(upper)@X(-14.1*t)@Z(5.18*t)@upper@matrix(b.q[:,14]))
 for _ in range(3):
  first,second=eyes(a),eyes(b)
  # Both notice the swimmer just below their rail. The answer is late.
  swim=path(f,[(1111.,30.62,55.2,1.14),(1152.,30.71,55.,1.32),(1181.,31.08,54.62,1.19),(1222.,31.66,53.33,1.31)]).T
  x=B._sightline(a,second,swim,arc(f,1151.6,1159.,1193.4,1203.))
  y=B._sightline(b,first,swim,arc(f,1155.4,1172.,1180.,1197.1))
  for p in (a,b):
   p.q[:,[4,5,20,21,22,23,24]]=p.start[:,[4,5,20,21,22,23,24]]
  look(a,x,[(1116.,2.,1.24,1.6),(1137.,-4.,-.41,3.1),(1145.,-5.5,1.23,1.6),
        (1152.,1.,-1.94,2.),(1164.,3.4,-1.78,-1.41),(1173.,1.36,2.1,-2.19),
        (1193.,-1.44,.84,-1.59),(1200.,-3.2,-2.57,.82),(1206.,2.2,.744,2.71),(1218.,1.32,-.02,1.)],1.78,
      [(1135.,2.31,2.22),(1139.5,2.09,3.17),(1146.05,1.84,2.51)],(1198.4,))
  look(b,y,[(1122.,1.,1.11,-2.3),(1132.,5.64,-1.34,-.72),(1144.,4.,3.53,-3.76),(1149.,2.,-.21,-.81),
            (1160.,1.58,-1.13,1.46),(1169.,-3.67,-1.89,2.75),(1179.,-4.43,1.,1.5),
            (1192.,.4,2.04,-1.4),(1198.,4.11,-1.75,-2.3),(1208.,4.,1.76,1.11),(1221.,2.,-.1,-1.11)],1.61,
      [(1151.48,2.36,1.62),(1157.,2.97,3.81),(1166.,2.02,3.26),(1170.6,1.93,2.65),(1194.,3.14,3.21)])
def wave(p):
 f=p.f
 carry(p,[(1167.,0,0,0,0,0),(1205.,-21.,9.,-14.,-4.69,-1.79),
          (1222.,-11.,8.5,-9.,-1.91,-.52),(1237.,16.,8.,-10.,3.36,1.35),(1254.,14.,5.,-9.73,.4,1.37),
          (1270.,-19.,13.,-14.,-4.6,-1.73),(1285.,-23.,11.,-17.,-4.7,-2.02),
          (1302.,-9.,9.,-7.,-1.4,-.73),(1328.,24.,-1.,-12.,4.1,2.41),(1371.,0.,0.,0.,0.,0.)])
 lean(p,[(1188.,3.72,2.31,1.),(1208.,-12.2,8.73,-3.5),(1217.,-13.1,6.71,-2.4),
         (1234.,1.74,1.03,2.84),(1251.,-6.3,-2.46,.681),(1266.,-10.54,-1.61,-2.72),
         (1276.,-12.,-1.18,-3.2),(1292.,-3.,2.8,-1.23),(1306.,8.1,5.2,4.41),(1333.,16.32,11.22,5.02)])
 # Raise the arm on the landward side. The upper arm leads, the
 # fingers tip at the crest of the wave, then the arm falls away.
 side=-1
 rows=[(1177.,-8.,12.,13.,21.,-12.,-5.,1.,1.,1.),
       (1215.,-11.,16.,7.,19.,-9.,-7.,-2.,1.2,1.1),
       (1233.,-17.,21.,1.,24.,-9.,5.,-.1,1.9,3.7),
       (1241.,-3.,37.,14.,46.,-7.,-2.,2.7,5.12,1.32),
       (1248.,18.,54.,37.,76.,3.,5.,6.84,11.,1.81),
       (1254.,29.,72.,61.,104.,-3.,-4.,2.21,14.3,1.29),
       (1259.,32.,71.,55.,79.,2.,-7.,-7.69,16.,2.23),
       (1265.,29.,78.,61.,108.,.8,-3.,7.38,14.2,3.45),
       (1270.,34.,72.,57.,84.,-4.,-8.,-6.,16.,1.67),
       (1278.,24.,60.,49.,93.,7.,4.,4.73,12.4,2.83),
       (1289.,7.,26.,26.,51.,-11.,-2.,3.64,6.37,4.13),
       (1302.,-9.,13.,7.,27.,-8.,2.45,1.41,2.7,2.98),
       (1313.,-4.,16.,12.,32.,-8.,.12,.2,2.3,1.9),(1340.,7.,12.,6.,18.,-9.,1.,1.,1.1,3.1)]
 j=14;a,b,c=P._neutral(p.links,j)
 swing,reach,twist,flex,spin,wrist,dev,lift,lead=path(f,rows)
 p.set(j-1,Z(-side*lead)@Y(-side*lift),p.weight)
 p.set(j,X(-swing)@Y(-side*reach)@Z(side*twist)@a,p.weight)
 p.set(j+1,a.T@X(-flex)@Z(.61*side*spin)@b,p.weight)
 p.set(j+2,b.T@Z(.39*side*spin)@X(-wrist)@Y(side*dev)@c,p.weight)
 d=arc(f,1204.,1221.,1234.,1252.)
 e=arc(f,1247.,1264.,1278.,1306.)
 p.set(7,Y(-2.16*d-6.36*e)@X(4.66*e)@matrix(p.q[:,7]))
 p.set(6,Y(-3.91*d+1.68*e)@matrix(p.q[:,6]))
 rider=path(f,MARK_449).T
 spectator=still(p,(25.11,46.23,1.33))
 x=B._sightline(p,spectator,rider,ramp(f,1222.,1232.1))
 look(p,x,[(1207.,2.22,-1.47,1.),(1218.,6.15,-3.2,-.24),(1228.,3.84,-.46,-1.74),
       (1234.,-.71,1.6,-3.),(1245.,-3.51,-1.31,-.87),(1258.,-6.72,.62,4.1),
       (1267.,-4.36,2.81,2.27),(1282.,.51,1.53,-2.76),(1316.,3.,2.,1.)],2.51,
       [(1247.,2.81,3.86),(1254.2,3.44,6.38),(1266.,1.71,1.11)],(1226.8,))

GLOW='Glints in the side aisles'
EDGES=[(1,0.),(948.375,0.),(968,.142),(1001,.936),(1042,1.),(1441,1.)]
RIBS=[(1,17.4),(948.375,17.4),(998,2.87),(1034,2.35),(1242,2.27),(1441,2.4)]
def textiles(sc):
 from pummel import light,weave
 # Link stamped emblems to the same weave as their jerseys.
 # Copy the node actions too, keeping the shader timing local to
 # the wearer when a stamped and plain material share the animation.
 for k in NEAR+SUPPORT:
  for sl in sc.objects[NAMES[k]['name']].material_slots:
   material=sl.material
   if not material or not material.use_nodes:continue
   if not any(nd.type=='VALUE' and nd.label=='Light over creased wool' for nd in material.node_tree.nodes):continue
   if 'jersey' not in material.name:
    v=material.copy()
    v.name=material.name[:46]+' jersey'
    sl.link='OBJECT';sl.material=v
 tint={609:(1.008,.978,.942),614:(.963,.933,.909),615:(.957,.893,.901),
       622:(.928,.871,.878),623:(.988,.921,.918),617:(.924,.867,.84)}
 tally=light.palette(sc,NAMES,NEAR+SUPPORT,EDGES,GLOW,tint)
 for k in NEAR+SUPPORT:
  o=sc.objects[NAMES[k]['name']]
  for m in o.material_slots:
   if m.material and m.material.use_nodes and 'jersey' in m.material.name:
    ad=m.material.node_tree.animation_data
    if ad and ad.action and ad.action.users>1:ad.action=ad.action.copy()
  tally[k].append(weave.sew(o,RIBS))
 print('Aisle lighting',tally,flush=True)
 return tally

def apply(sc):
 for pair,fun in [((622,623),exchange),((614,615),poolside),((609,),wave)]:
  play(sc,pair,fun)
 return textiles(sc)

def verify(sc):
 import bpy,dilation
 for k in NEAR:
  actor=sc.objects[NAMES[k]['name']]
  assert actor.parent.animation_data.action[TAG]>66
 for k in NEAR+SUPPORT:
  o=sc.objects[NAMES[k]['name']]
  assert dilation.REST in o.data.attributes
  assert any(m.type=='NODES' and m.node_group.name==dilation.SUPPORT for m in o.modifiers)
  for m in o.material_slots:
   if m.material and m.material.use_nodes:
    assert all(l.is_valid for l in m.material.node_tree.links)
 for tag in [' • flesh',' • wool',' • wet locks']:
  assert bpy.data.node_groups[GLOW+tag].users
 return True
