"""An exchange on the high platform while a swimmer takes the board. Rotate from the hip.
The bathers on the landward side of the rail are off camera while the lens dips to the slide."""
from finishes import *
from reactionpass import Actor,arc,pulse,cue,xq,yq,zq
from wetwool import fill
from handles import morph
import json
from functools import lru_cache
from pathlib import Path
P=ROOT/'geometry'/'close'
@lru_cache(None)
def company():
 return {q['seed']:q for n in ('deck','north','lookout','planks','longpool','saline','action','southpool') for q in json.loads((ROOT/'geometry'/'perf'/(n+'.json')).read_text())['people']}
def actor(sc,k):
 return sc.objects[company()[k]['name']]
def place(o,f1,f2,floor,sx,sy,sz,dx=0.,dy=0.):
 # Key both rig and root around the same floor plane. Pins feet in world space.
 r=o.parent
 assert r.parent is None and np.allclose(r.scale,[1.]*3)
 assert not any(c.data_path=='scale' for c in r.animation_data.action.fcurves)
 animate(r,'scale',[1.,f1,f2,1440.],[[1.]*3]*2+[[sx,sy,sz]]*2)
 for c in r.animation_data.action.fcurves:
  if c.data_path!='location':continue
  col=c.array_index
  if col<2 and dx==dy==0:continue
  q=np.empty((len(c.keyframe_points),2),'f')
  c.keyframe_points.foreach_get('co',q.ravel())
  f,v=q.T
  addpts=[(m,c.evaluate(m)) for m in [f1,f2] if min(abs(f-m))>1.e-3]
  if addpts:
   q=np.vstack([q,np.asarray(addpts,'f')]);q=q[np.argsort(q[:,0])];f,v=q.T
  w=np.clip((f-f1)/(f2-f1),0.,1.)
  v+=w*([dx,dy][col] if col<2 else (v-floor)*(sz-1.))
  if addpts:c.keyframe_points.add(len(addpts))
  c.keyframe_points.foreach_set('co',np.ascontiguousarray(q,'f').ravel())
  ix=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
  c.keyframe_points.foreach_set('interpolation',np.full(len(q),ix,np.int32))
  c.update()
 r.animation_data.action.update_tag();r.update_tag()
def current(sock):
 return sock.links[0].from_socket if sock.is_linked else sock.default_value
def add_weight(t,fr,x,y,tag='Passing the slide'):
 k=node(t,'ShaderNodeValue',x,y);k.label=tag
 for f,v in ((1,0.),(fr[0],0.),(fr[1],1.),(1440,1.)):
  k.outputs[0].default_value=v;k.outputs[0].keyframe_insert(data_path='default_value',frame=f,group=tag)
 return k.outputs[0]
def skin(o,k,fr,pigment,damp=.83):
 slot=next(s for s in o.material_slots if 'close view' in s.material.name or 'Patrons •' in s.material.name)
 m=slot.material
 assert slot.link=='OBJECT'
 if m.users!=1:
  m=m.copy();m.name='Skin • '+str(k);slot.material=m
 t=m.node_tree
 bs=[q for q in t.nodes if q.type=='BSDF_PRINCIPLED']
 far=max(q.location.x for q in t.nodes)+128
 w=add_weight(t,fr,far-416,-2308)
 pos=node(t,'ShaderNodeTexCoord',far-548,-1592).outputs['Generated']
 xyz=vec(t,'MULTIPLY',pos,(1.06,.522,1.775),far-269,-1429)
 low=noise(t,xyz,13.527,3.76,.636,far-49,-1449)
 speck=noise(t,xyz,96.338,2.17,.536,far-49,-1871)
 # Light breaks up first on the forearm, and the dry high points of the cheek.
 wash=calc(t,'MULTIPLY_ADD',low,.763,calc(t,'MULTIPLY',speck,.237,x=far+154,y=-1727),x=far+368,y=-1533)
 chroma=ramp(t,wash,[(.18,(.862,.756,.649)),(.368,(.955,.878,.812)),(.557,(.984,.998,.981)),(.721,(1.047,1.147,1.116))],far+541,-1980,'B_SPLINE')
 d=rgb(t,'MULTIPLY',pigment,chroma,.897,far+854,-1697)
 scat=ramp(t,wash,[(.147,.922),(.349,.866),(.524,.337),(.654,.101),(.735,.031)],far+506,-1271,'EASE')
 for j,b in enumerate(bs):
  x,y=far+1306,1052-1521*j
  b.location.x=x+718
  connect(t,b,'Base Color',rgb(t,'MULTIPLY',current(b.inputs['Base Color']),d,w,x+96,y))
  sock=b.inputs['Roughness']
  r=calc(t,'MULTIPLY_ADD',scat,.188,-.019,x=x-144,y=y-375)
  connect(t,b,'Roughness',calc(t,'MULTIPLY_ADD',r,w,current(sock),x=x+105,y=y-375))
  for n,gain,j0 in [('Coat Weight',.771,0),('Specular IOR Level',.407,1)]:
   v=current(b.inputs[n]);bt=y-632-276*j0
   q=calc(t,'MULTIPLY_ADD',scat,-gain*damp,-.068,x=x-346,y=bt)
   g=calc(t,'MULTIPLY_ADD',q,w,1.,x=x-113,y=bt)
   connect(t,b,n,calc(t,'MULTIPLY',g,v,x=x+109,y=bt))
 for q in t.nodes:
  if q.type=='OUTPUT_MATERIAL':q.location.x=far+2897
  if q.type=='MIX_SHADER':q.location.x=far+2587
def dyes(o,k,fr,tint,ink=1.):
 # Tint the dyed yarn before the white transfer. Both cloth and stamped variant stay registered.
 types=list(np.load(ROOT/'geometry'/'people'/(company()[k]['key']+'.npz'))['materials'])
 for name in ('cloth','logo'):
  if not name in types:continue
  slot=o.material_slots[types.index(name)]
  m=slot.material
  if slot.link=='DATA':slot.link='OBJECT';slot.material=m
  if m.users!=1:
   m=m.copy();m.name=f'Bathers • {k} '+name;slot.material=m
  t=m.node_tree
  light=next(q for q in t.nodes if q.type=='GROUP' and q.node_tree.name.startswith('Sea light'))
  target=light.inputs[0]
  if name=='logo' and target.links[0].from_node.type=='MIX_RGB':
   p=target.links[0].from_node
   target=p.inputs[1]
  old=current(target);assert isinstance(old,bpy.types.NodeSocket)
  x,y=light.location
  weight=add_weight(t,fr,x-1446,y+1663)
  sheen=node(t,'ShaderNodeTexCoord',x-1241,y+1745).outputs['Generated']
  water=noise(t,sheen,5.661,3.15,.481,x-954,y+1744)
  edge=calc(t,'MULTIPLY_ADD',water,.45,.775,x=x-728,y=y+1278)
  yarn=rgb(t,'MULTIPLY',tint,edge,1.,x-509,y+1402)
  let=rgb(t,'MULTIPLY',old,yarn,weight,x-121,y+1183)
  connect(t,light,target,let)
  if name=='logo' and ink!=1. and 'p' in locals():
   fade=calc(t,'MULTIPLY_ADD',weight,ink-1.,1.,x=x-493,y=y+1847)
   connect(t,p,0,calc(t,'MULTIPLY',fade,current(p.inputs[0]),x=x-187,y=y+1600))
def high(k,p):
 f=p.frame
 if k==581:
  v=arc(f,761,773,797,816)
  q=arc(f,797,813,828,851)
  p.body(-12.*v,5.24*v+10*q,-4.6*v+3*q)
  p.glance(22.*v-5.*q,13.*v+6*q,4.8*v)
  p.eyes(11.,6.,v)
  p.jaw(4.62*arc(f,775.,781.,784.,792.))
  p.blink(32.76,34.28)
 if k==582:
  # Shorter man in the red-trimmed jersey. He consults his taller companion,
  # then stops talking as he sees the start of the approach.
  a=arc(f,755,772,789,808)
  e=arc(f,753,768,797,820)
  b=arc(f,792,805,848,879)
  call=arc(f,804,813,825,845)
  p.body(17.4*a-13.9*b,4.4*a-6.3*call+11.3*arc(f,825,839,848,867),-7.4*e-3.71*b)
  p.turn(34,8,6.72,a);p.eyes(13,1.,a)
  p.turn(-3.5,4.4,8.77,b)
  p.eyes(-3.,-1.,b)
  p.free_arm(1,10.8,9.6,b)
  p.glance(0.,-28.*arc(f,820,841,849,871),0.)
  p.jaw(6.*arc(f,775.,782.,785.,794.))
  p.blink(32.96,34.71)
 if k==583:
  # Watch the diver from the gap in the railing. The torso carries both folded arms.
  a=arc(f,754,771,797,806)
  w=arc(f,755,768,857,884)
  dip=arc(f,797.6,812.1,837.8,864.)
  b=arc(f,785.,806.,849.,880.)
  p.body(-11.8*a+4.91*b,4.41*w+16.91*dip,-3.91*a+6.741*dip)
  p.turn(-4.,20.6-31*arc(f,816.,841.,849.,869.),-4.3,b)
  p.eyes(.742,4.21-10.*arc(f,819.,837.,850.,865.),b)
  p.jaw(1.84*arc(f,825.,831.,834.,842.))
  p.blink(33.94)
 if k==584:
  a=arc(f,760.,778.,791.,802.)
  b=arc(f,789.,804.,837.,860.)
  c=arc(f,818.,835.,839.,873.)
  p.body(-12.441*a-6.38*b,5.6*a-5.77*b+14.14*c,-5.311*b+2.67*c)
  p.turn(-16.,8.92-32.47*c,6.37,b)
  p.eyes(-8.,3.-13.78*c,b)
  p.glance(-3.*c,-6.72*c,-2.18*c)
  p.jaw(5.34*arc(f,812.,819.,822.,831.))
  p.blink(33.61,35.11)
def play(sc,k,limits,function):
 o=actor(sc,k)
 r=o.parent;perf=Actor(r);q=perf.perform(k,limits,function)
 perf.action.update_tag();r.update_tag()
 print('Cues',k,len(q),flush=True)
def highbank(sc):
 for k,scales,move in [(579,(.973,.96,.936),(.28,.09)),(581,(1.082,1.21,1.068),(-.51,.126)),(582,(1.145,1.175,.958),(.367,.042)),(583,(.984,1.033,1.04),(-.099,-.228)),(584,(.921,.944,.934),(.24,.143))]:
  o=actor(sc,k)
  place(o,737,751,4.89,*scales,*move)
  if k in [581,582,583,584]:play(sc,k,(738,891),high)
 shades={556:(.976,.961,.976),557:(.792,.786,.806),558:(1.068,1.011,.956),559:(.892,.881,.817),560:(.967,.969,.934),
  579:(.917,.836,.793),580:(.95,.963,.972),581:(1.098,1.089,1.054),582:(.762,.681,.63),583:(1.014,1.087,1.105),584:(.923,.848,.713)}
 hues={581:(.875,1.434,1.083),582:(2.278,1.036,.761),583:(.831,.813,.827),584:(1.284,1.585,1.779),557:(.828,.767,.695),556:(.879,.963,1.131)}
 for k,tint in shades.items():
  o=actor(sc,k)
  fr=(736,754) if k>=579 else (721,770)
  skin(o,k,fr,tint)
  if k in hues:dyes(o,k,fr,hues[k],{582:.732,584:.572}.get(k,1.))
 sc.frame_set(1);bpy.context.view_layer.update()
 return len(shades)
def apply(sc):
 print('Attendants',highbank(sc),flush=True)
