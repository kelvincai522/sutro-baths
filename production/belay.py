"""The two ropes. A shoulder takes the weight as the opposite hand opens.

All distances are in metres, the weight path is expressed in coordinates
travelling with the ropes. The last arc of flight is integrated backwards
from the photographed point of entry. The actual measured foot paths at
the surface and the submerged trajectory are retained.
"""
import numpy as np
from slowpull import X,Y,Z,unit,inverse,move,matrix,quaternion,xyz,basis,PARENTS
from swanfall import mass,pose
from toboggan import _through,_rows,_BONES
from catchturn import smooth,join,path,arc

BODY='The flying rings  ·  443'
TRIM='Sea bathing • 443'
RING='Pair of flying rings • 62.43m'
GRASP='Loaded rings • finger release'
FIRST,LAST=535.,606.
LOOSE=(595.679,596.622)

def delta(f,*keys):
 return path(f,keys,.47)

def project(m,d):
 return m-np.sum(m*d,axis=-1,keepdims=True)*d

def scene_pose(sk,q,r,p):
 a,u=pose(sk,q)
 M=matrix(r)[:,None]
 return p[:,None]+move(M,a),M@u

def weights(sk,q,r):
 a,u=pose(sk,q)
 return move(matrix(r),mass(sk,a,u)[0])

def grip(f,sk,pivot,angle,root,base,loc,reference,side,d):
 j=7 if side>0 else 14
 start=reference[0][:,j]
 hold=pivot+move(angle,[-.117,-side*.304,2.722+(.062 if side<0 else 0.)-7.193-.329])
 # Near shoulder slips first. As a fist opens the wrist falls away from
 # the ring, then runs out ahead. The far arm stays higher and the hand
 # trails a little longer. Avoid passing back through the wood on release.
 n=f-LOOSE[int(side<0)]
 draw,width,down=path(n,[
  (-1.,0.,0.,0.),(0.,0.,0.,0.),(.48,.003,.009,.010),
  (1.35,.033,.041,.041),(2.45,.107,.105,.123),
  (3.75,.219,.187,.267),(5.4,.313,.241,.421),
  (6.1,.323,.269,.505),(8.,.366,.337,.772)],.20)
 clear=move(angle,xyz(-draw*(1.02 if side>0 else .83),-side*width, -down))
 # Lift the base of the thumb out of the loop. Solve the moving wrist
 # on the free side of the lower arc before letting the arm extend.
 outward,lower=path(n,[(-1.14,0,0),(-.44,.99,.5),(-.14,4.9,2.),
   (.23,14.,3.),(.70,18.,8.),(.98,21.,9.),(1.49,39.,14.),(2.,36.,17.),
   (2.5,19.,9.),(3.1,0.,0.)],.085)
 initial=hold+clear+move(angle,xyz(0.,-.001*side*outward,-.001*lower))
 # Blend back into the incoming splash's measured elbow and palm.
 end=reference[1][:,j+2]
 u=arc(f,FIRST,554.,600.09 if side>0 else 600.98,605.75)
 target=initial+(end-initial)*(1-u[:,None])
 off=target-start
 b=sk[:,1]-sk[:,0]
 l,m=np.linalg.norm(b[j:j+2],axis=-1)
 dst=np.linalg.norm(off,axis=-1)
 dist=np.clip(dst,.193,l+m-.00235)
 direction=off/dst[:,None]
 a=(l*l-m*m+dist*dist)/(2.*dist)
 h=np.sqrt(np.maximum(0,l*l-a*a))
 # Flexion planes are defined with the old humerus as a direction,
 # continuing through supination, with a small asymmetric rotation.
 old=reference[1];axes=reference[2]
 oa=old[:,j+1]-old[:,j];ob=old[:,j+2]-old[:,j+1]
 previous=unit(project(oa,unit(oa+ob)))
 fore=project(move(angle,xyz(.21+.26*np.cos(.142*(f-574)+side*.52),-side, -.11)),direction)
 drop=smooth(f,595.7,600.4)
 mixed=project(previous,direction)
 pole=unit((.49+.51*drop[:,None])*mixed+(.51-.51*drop[:,None])*fore)
 el=direction*a[:,None]+pole*h[:,None]
 wr=direction*dist[:,None]-el
 U=basis(el,wr)@inverse(basis(oa,ob))@axes[:,j]
 B=basis(wr,-el)@inverse(basis(ob,-oa))@axes[:,j+1]
 # The fist rotates only after the fingers leave the ring.
 spin,tilt=path(n,[(0.,0.,0.),(1.,1.7,3.9),(2.39,13.8,16.8),(4.09,23.1,8.),(6.,14.2,2.1),(8.,0.,0.)])
 A=reference[3][:,j-1]
 palm0=angle@base@Y(-tilt)@Z(side*spin)
 hand=join(quaternion(axes[:,j+2]),palm0,arc(f,FIRST,554.,LOOSE[int(side<0)]+2.06,603.82))
 for k,v in enumerate((inverse(A)@U,inverse(U)@B,inverse(B)@matrix(hand))):
  d[:,j+k]=join(d[:,j+k],v,arc(f,FIRST,549.,603.86,605.85))
 return dst-dist

def solve(f,sk,loc,rootq,local,angle,p,notes=None):
 old,Q=scene_pose(sk,local,rootq,loc)
 com=mass(sk,old,Q)[0]
 R=Y(np.rad2deg(angle))
 M=matrix(rootq)
 # Cocking the pelvis and lifting one shoulder load the two unequal
 # suspensions. On the return he tucks his left leg and looks down.
 roll,lean,turn,drag,dip,lateral=delta(f,
    (535,0,0,0,0,0,0),(548,4.9,1.1,-2,.001,.040,.009),
    (557,6.8,-3.2,-5,.021,.065,.017),
    (567,5.5,-1.2,-1.3,.010,.041,.009),
    (576,7.9,3.7,5.4,-.017,.069,-.003),
    (583,6.3,4.6,3.4,-.011,.082,-.013),
    (587,7.1,3.4,.9,-.006,.077,-.013),
    (592,7.9,-.7,-3.2,.013,.035,-.006),
    (595,6.4,-1.5,-4.7,.012,.011,-.003),
    (596.4,5.8,-.9,-4.,.01,.006,0),
    (599,2.1,.2,-.3,.005,0.,0.),
    (602,-.71,1.25,.75,0.,0.,0.),
    (605,0,0,0,0,0,0))
 w=arc(f,535.,548.,600.,604.7)
 r=join(rootq,R@X(.39*roll)@Z(.47*turn)@Y(lean)@inverse(R)@M,w)
 d=local.copy()
 for j,v in [(1,.21),(2,.225),(3,.175)]:
  d[:,j]=join(local[:,j],Y(roll*v)@Z(.53*turn*v/.61)@X(-lean*v*.38)@matrix(local[:,j]),w)
 # Ease the chin in before dropping. The eye target leads the turn.
 nod,gaze=delta(f,(535,0,0),(550,-2.8,1.7),(561,-1.,6.),(568,-6.,9.4),
   (578,-10.4,5.),(583,-8.4,2.1),(589,-14.1,-1.5),(593,-16.7,-3.2),
   (596.5,-12.7,-3.8),(600,-5.3,.8),(604,0,0))
 for j,v in [(4,.42),(5,.58)]:
  d[:,j]=join(local[:,j],Y(-.54*roll*v)@X(nod*v)@Z(gaze*v)@matrix(local[:,j]),w)
 for s in (1,-1):
  i=0 if s>0 else 7
  flex,bend,spread,point=path(f,[
    (535.,0,0,0,0),(550.,-2.8,2.2,1.3,1.8),
    (558.,1.9,5.4,1.9,2.4),(565.,6.,4.,1.6,-1.3),
    (573.,12.6,14.5,2.9,-6.7),(582.,7.2,17.3,4.1,-2.5),
    (588.,-.9,8.6,3.7,4.9),(593.,-4.4,.8,2.9,4.1),
    (597.,-2.3,1.1,1.8,2.9),(601.,2.1,1.,.4,1.6),(604.,0,0,0,0)]
    if s>0 else [
    (535.,0,0,0,0),(551.,3.2,7.9,1.1,3.1),(560.,-4.8,.8,.2,-1.6),
    (568.,-3.7,-.5,-.8,1.9),(575.,-4.1,-4.1,-.2,5.1),
    (581.,.4,-3.9,.7,3.6),(590.,5.1,2.1,1.6,-1.8),
    (596.,3.4,5.1,1.4,-2.6),(600.,1.4,2.2,.3,-.8),(604.,0,0,0,0)])
  shrug=2.1+2.8*smooth(dip,.02,.081)-3.5*smooth(f,593.7,596.98)
  if s<0:shrug+=3.1*smooth(dip,.028,.080)
  if s>0:shrug-=3.5*arc(f,592.,595.5,596.1,599.)
  mods={6:Z(-s*(1.9+.27*turn))@Y(-s*shrug),10:X(flex)@Y(-s*spread)@Z(s*spread*.69),
        11:X(-bend),12:X(point)@Z(-s*.57*point)}
  for j,A in mods.items():
   d[:,j+i]=join(local[:,j+i],A@matrix(local[:,j+i]),w)
 # Use the segment mass estimates to solve the pelvis trajectory and
 # upper limbs together. The centre of mass follows the original water
 # contact position and velocity backwards under gravity.
 at=lambda t:np.array([np.interp(t,f,c) for c in com.T])
 h=(f-604.)/24.
 c0=at(604.);v=24*(at(604.5)-at(603.5))
 airborne=c0[None]+h[:,None]*v[None]+xyz(0.,0.,-.5*9.809*h*h)
 supported=com+move(R,xyz(drag,lateral,-dip))
 u=smooth(f,594.2,596.68)
 desired=(1.-u[:,None])*supported+u[:,None]*airborne
 active=arc(f,FIRST,549.,603.33,604.42)
 desired=com+active[:,None]*(desired-com)
 base=[inverse(R[np.argmin(abs(f-578.))])@Q[np.argmin(abs(f-578.)),j] for j in (9,16)]
 x=loc.copy()
 q=d.copy()
 for iteration in range(6):
  u=desired-weights(sk,q,r)
  x=loc+arc(f,FIRST,546.,603.42,605.875)[:,None]*(u-loc)
  P,A=scene_pose(sk,d,r,x)
  reference=(P,old,Q,A)
  q=d.copy()
  excess=[grip(f,sk,p,R,r,base[k],x,reference,s,q) for k,s in enumerate([1,-1])]
 if notes is not None:
  notes.update(centre=desired,arc=airborne,weights=weights(sk,q,r)+x,excess=np.stack(excess,axis=-1))
 return x,r,q

def rewrite(c,f,values):
 import bpy
 rows=_rows(c)
 a,b=f[0],f[-1]
 s=rows[:,0]
 z=np.r_[rows[s<a],np.stack([f,values],axis=-1),rows[s>b]].astype('f')
 assert np.min(np.diff(z[:,0]))>0 and np.isfinite(z).all()
 keys=c.keyframe_points
 mode=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
 keys.clear()
 keys.add(len(z))
 keys.foreach_set('co',z.ravel())
 keys.foreach_set('interpolation',np.full(len(z),mode,dtype=np.int32))
 c.update()
 assert len(keys)==len(z)
def clock(o):
 action=o.parent.animation_data.action
 assert action.users==1
 groups={}
 for c in action.fcurves:groups.setdefault(c.data_path,[]).append(c)
 marks=_rows(groups['location'][0])[:,0]
 f=np.unique(np.r_[np.arange(FIRST,LAST+.01,.25),
                     np.arange(594.,603.25,.125),marks[(marks>FIRST)&(marks<LAST)]])
 def read(path,fallback):
  if path not in groups:return np.broadcast_to(np.array(fallback),(len(f),len(fallback))).copy()
  channels=sorted(groups[path],key=lambda c:c.array_index)
  assert len(channels)==len(fallback) and all(not c.modifiers for c in channels)
  return np.array([[c.evaluate(float(t)) for t in f] for c in channels]).T
 def write(path,x,y):
  if np.max(abs(x-y))<1.e-7:return 0
  assert np.max(abs(x[[0,-1]]-y[[0,-1]]))<1.e-8
  if x.shape[1]==4:
   assert np.min(np.sum(xy_unit(y[1:])*xy_unit(y[:-1]),axis=1))>.91,path
  for c in groups[path]:rewrite(c,f,y[:,c.array_index])
  return len(groups[path])
 return f,read,write
xy_unit=unit

def recoil(ring):
 """Unloaded fibre recovers a few millimetres, the loops continue swinging.
 A constant axial pivot keeps the hardware at the beam in place."""
 assert ring.data.shape_keys is None
 a=ring.shape_key_add(name='Two taut suspensions',from_mix=False)
 v=np.empty(3*len(a.data),dtype='f');a.data.foreach_get('co',v)
 v=v.reshape(-1,3).astype(float)
 x,y,z=v.T
 f=np.arange(593.,651.001,.25)
 arrays={}
 for s,t,word in [(1,LOOSE[0],'Near'),(-1,LOOSE[1],'Far')]:
  n=(f-t)/24.
  h=np.maximum(0.,n)
  presence=smooth(f,t-.38,t+1.46)*smooth(f,651.,630.)
  k=(s*y<0).astype(float)
  # The cord curves in the middle as a wave returns to the fixture.
  end=2.722+(.062 if s<0 else 0.)-7.193
  u=np.clip((-z-.29)/(-end-.422),0,1)
  attach=u*k
  bow=np.sin(u*np.pi)*k
  tang=np.exp(-h*.81)*np.sin((1.56+.046*s)*h)
  short=np.exp(-h*3.5)*np.sin(h*17.43+.42*s)
  twist=np.deg2rad(21.4 if s>0 else -13.71)*np.exp(-h*1.4)*np.sin((8.1-.79*s)*h)
  # Rotate the two wooden rims about their respective lashings. The paired
  # sin and cos keys preserve the circular section exactly.
  w=attach*smooth(-z,-end-.174,-end+.008)
  g=xyz(x+.117,y+s*.304,0.)*w[:,None]
  arrays[word+' • arc']=(xyz(attach,0.,0.),presence*((-.108 if s>0 else .071)*tang+.0061*s*short))
  arrays[word+' • outside']=(xyz(0.,attach,0.),presence*(-s*(.177 if s>0 else .106)*tang-.0064*short))
  arrays[word+' • contract']=(xyz(0.,0.,attach),presence*(.0157-.0049*short-.0041*tang))
  arrays[word+' • hemp wave']=(xyz(.4*bow,-s*bow,0.),presence*.0178*short)
  arrays[word+' • turn']=(xyz(-g[:,1],g[:,0],0.),presence*np.sin(twist))
  arrays[word+' • radius']=(g,presence*(np.cos(twist)-1.))
 keys=ring.data.shape_keys
 import bpy
 action=bpy.data.actions.new('Hemp and beech • separate recoil')
 keys.animation_data_create();keys.animation_data.action=action
 mode=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
 for name,(d,w) in arrays.items():
  key=ring.shape_key_add(name=name,from_mix=False)
  key.slider_min=-1.;key.slider_max=1.
  key.data.foreach_set('co',np.float32(v+d).ravel())
  key.value=0.
  key.keyframe_insert(data_path='value',frame=1.)
  fc=action.fcurves.find(key.path_from_id('value'))
  pts=fc.keyframe_points
  pts.add(len(f))
  rows=np.vstack([[1.,0.],np.stack((f,w),axis=1)])
  pts.foreach_set('co',np.float32(rows).ravel());pts.foreach_set('interpolation',np.full(len(rows),mode,np.int32))
  fc.update()
  assert not fc.evaluate(654) and not fc.evaluate(594)
 ring.data.update()
 ring['The two ropes']='The nearer hand opens first. Recovery of the twisted suspensions is resolved into the two lower attachments and a return wave in each rope.'
 return len(arrays)

def fingers(body):
 """Replace the common radial hand driver by separate curves. The old
 common channel is retained and supplies poses outside the release."""
 import bpy
 g=body.modifiers[GRASP].node_group
 c=next(c for c in g.animation_data.action.fcurves)
 gain=next(n for n in g.nodes if n.type=='VALUE')
 original=list(gain.outputs[0].links)
 assert len(original)==1
 output=original[0].to_socket
 a=g.nodes.new('ShaderNodeSeparateXYZ')
 pos=g.nodes.new('GeometryNodeInputPosition')
 pos.location=(-1950.,-334.);a.location=(-1750.,-340.)
 g.links.new(pos.outputs[0],a.inputs[0])
 sel=g.nodes.new('ShaderNodeMath');sel.operation='GREATER_THAN'
 sel.inputs[1].default_value=0.;sel.location=(-1566.,-340.)
 g.links.new(a.outputs[0],sel.inputs[0])
 res=g.nodes.new('ShaderNodeMix');res.data_type='FLOAT';res.location=(-1145.,-170.)
 g.links.new(sel.outputs[0],res.inputs[0])
 # Delay the palm on the high, far rim. The low rim has the larger kick.
 f=np.arange(592.,600.01,.125)
 for k,t in enumerate(LOOSE):
  n=g.nodes.new('ShaderNodeValue')
  n.location=(-1377.,-420.+k*154.)
  n.label=('Near fingers','Far fingers')[k]
  sock=n.outputs[0]
  for time in [592.,600.]:
   sock.default_value=c.evaluate(time)
   sock.keyframe_insert(data_path='default_value',frame=time)
  fc=g.animation_data.action.fcurves.find(sock.path_from_id('default_value'))
  src=_rows(c);src=src[src[:,0]<592.]
  rows=np.vstack((src,np.stack((f,smooth(f,t+1.88,t-1.22)),axis=1)))
  rewrite(fc,rows[:,0],rows[:,1])
  g.links.new(sock,res.inputs[3-k])
 assert all(i.is_valid for i in g.links)
 g.links.new(res.outputs[0],output)
 g.update_tag()
 return len(g.animation_data.action.fcurves)

def apply(sc):
 body=sc.objects[BODY];ring=sc.objects[RING]
 rig=body.parent
 assert sc.objects[TRIM].parent==rig and rig.rotation_mode=='QUATERNION'
 f,read,write=clock(body)
 p=read('location',rig.location);r=read('rotation_quaternion',rig.rotation_quaternion)
 bones=[rig.pose.bones[name] for name in _BONES]
 sk=np.array([[tuple(pb.bone.head_local),tuple(pb.bone.tail_local)] for pb in bones])
 paths=[pb.path_from_id('rotation_quaternion') for pb in bones]
 rest=np.stack([np.array(pb.bone.matrix_local.to_3x3()) for pb in bones])
 raw=np.stack([read(path,pb.rotation_quaternion) for path,pb in zip(paths,bones)],axis=1)
 local=raw.copy()
 local[:,:,1:]=np.einsum('tjk,jik->tji',raw[:,:,1:],rest)
 c=next(c for c in ring.animation_data.action.fcurves if c.data_path=='rotation_euler' and c.array_index==1)
 angle=np.array([c.evaluate(float(t)) for t in f])
 notes={}
 x,root,q=solve(f,sk,p,r,local,angle,np.array(ring.location),notes)
 err=np.max(abs((notes['arc']-notes['weights'])[(f>=596.75)&(f<604.)]))
 grip_err=max(np.max(np.abs(notes['excess'][f<t,i])) for i,t in enumerate(LOOSE))
 assert err<.00035 and grip_err<.0001,(err,grip_err)
 n=write('location',p,x)+write('rotation_quaternion',r,root)
 for j,path in enumerate(paths):
  off=q[:,j]-local[:,j]
  off[:,1:]=off[:,1:]@rest[j]
  n+=write(path,raw[:,j],raw[:,j]+off)
 rig.animation_data.action.update_tag()
 rig.update_tag()
 body['The last swing']='Separate flexor curves, movement of the shoulder blades, legs and gaze. Centre of mass constrained to gravity between release and the first toe entry.'
 return {'curves':n,'samples':len(f),'air error mm':err*1.e3,'hand error mm':grip_err*1.e3,'thumb':thumb(body,f,root,angle),'grip':fingers(body),'hemp':recoil(ring)}

def verify(sc):
 r=sc.objects[RING]
 keys=r.data.shape_keys
 assert len(keys.key_blocks)==13
 act=keys.animation_data.action
 assert len(act.fcurves)==12
 for c in act.fcurves:
  assert c.evaluate(593.)==0 and c.evaluate(652.)==0
 g=sc.objects[BODY].modifiers[GRASP].node_group
 assert len(g.animation_data.action.fcurves)==3
 assert all(i.is_valid for i in g.links)
 assert sc.objects[BODY].parent==sc.objects[TRIM].parent
 return 'The two arcs, hand releases and suspension recovery are present.'

WEB='Flying rings • base of thumb'
def thumb(body,f,root,angle):
 """Prevent the web crossing the lower wooden arc as each hand lets go."""
 from pathlib import Path
 import bpy
 from finishes import node,connect,vec
 from splash import start_nodes,output,named
 g,source=start_nodes(WEB)
 t=np.arange(593.,600.125,.0625)
 prev=None
 for k,s in enumerate(('near','far')):
  z=np.load(Path(__file__).resolve().parent/'pummel'/('contact%d.npz'%k))
  x=np.zeros(len(body.data.vertices),'f')
  x[z['indices']]=z['mask']
  label='Opposition • '+s+' hand'
  a=body.data.attributes.new(name=label,type='FLOAT',domain='POINT')
  a.data.foreach_set('value',x)
  group=named(g,label,-1397.,550.-695.*k)
  u=node(g,'ShaderNodeCombineXYZ',-1430.,247.-695.*k)
  u.label='Articulate the '+s+' thumb'
  d=path(t-LOOSE[k],[(-1.1,0.),(-.55,3.),(-.1,15.),(.45,22.),(1.18,32.),(1.57,22.),(2.,0.)],.1)[0]
  world=move(Y(np.rad2deg(angle)),[0.,0.,-1.])
  correction=move(inverse(matrix(root)),world)
  samples=np.stack([np.interp(t,f,a) for a in correction.T],axis=1)*d[:,None]*.001
  for j in range(3):
   a=u.inputs[j]
   for when in [593.,600.125]:
    a.default_value=0.
    a.keyframe_insert(data_path='default_value',frame=when)
   c=g.animation_data.action.fcurves.find(a.path_from_id('default_value'))
   rewrite(c,t,samples[:,j])
  off=vec(g,'SCALE',u,group,-1000.,480.-480.*k)
  prev=off if prev is None else vec(g,'ADD',off,prev,-754.,285.)
 g.animation_data.action.name=WEB
 setpos=node(g,'GeometryNodeSetPosition',-485.,560.)
 connect(g,setpos,0,source);connect(g,setpos,'Offset',prev)
 output(g,setpos,-124.,560.)
 mod=body.modifiers.new(WEB,'NODES');mod.node_group=g
 body.data.update()
 assert all(i.is_valid for i in g.links)
 return len(g.animation_data.action.fcurves)
