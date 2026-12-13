"""Irregular tension folds under the arms and across the waist. Fitted in garment space."""
from splash import axes
from onlookers import *
from math import sin
from handles import morph
from reactionpass import ease
from castdetails import ROLES
TAG='Pulled stitching'
def easev(x):
 x=x.clip(0.,1.)
 return x*x*(3.-2.*x)
def texture(data,key,k):
 v=data['v'].astype('d');x,y,z=v.T
 mats=list(data['materials'])
 keep=np.zeros(len(v),bool)
 for mat in ('cloth','piping','sash','logo','pants'):
  if mat in mats:keep[data['f'][data['mi']==mats.index(mat)].ravel()]=True
 front=easev((.017-y)/.10)
 # Several short transverse folds spread from points of strain around the sides.
 r=np.random.default_rng(k*27+41)
 tone=np.zeros(len(x));h=np.zeros(len(x));hi=np.zeros(len(x))
 sex=key[1]=='f'
 for s in (-1.,1.):
  left=1. if r.uniform()<.54 else -1.
  for i,(a,width,span) in enumerate([(-.088,.0135,.184),(-.009,.017,.154),(.082,.014,.172),(.128,.0102,.209),(.201,.0132,.19),(.312,.0134,.148),(.418,.0104,.117)]):
   start=a+r.normal(0.,.019)
   c=x*s
   reach=.191-c
   tilt=(-.504+.678*r.random()) if i>=4 else r.normal(.17*left,.17)
   bow=r.normal(.012,.006)
   curve=start+tilt*reach+.81*reach**2*(.5+r.random())-bow*np.sin(19.*reach)+.0061*np.cos((y-.5*c)*24.+k)
   length=span*r.uniform(.72,1.42)
   dist=z-curve
   d=dist/(width*r.uniform(.91,1.16))
   envelope=np.exp(-(np.abs(reach-.071)/length)**2.32)
   envelope*=front*(1. if not sex else (.57 if i<4 else .86))
   strength=r.uniform(.64,1.19)
   peak=np.exp(-.52*(d-.31)**2)
   valley=np.exp(-1.56*(d+1.07)**2)
   edge=np.exp(-3.1*(d-2.43)**2)
   h+=envelope*strength*(peak-.46*valley+.16*edge)
   tone+=strength*envelope*(.112*peak-.462*valley+.119*edge)
   hi+=strength*envelope*(.31*peak-.68*valley+.234*edge)
 mask=easev((.55-z)/.14)*easev((.289-np.abs(x))/.086)*easev((z+.2)/.09)*keep
 # One offset for each seam point and both sides of its piping avoids gaps between panels.
 h=np.clip(h,-.61,1.76)*mask
 col=np.clip(tone,-.511,.24)*mask
 n=np.column_stack((.77*x,y-.008,.126*(z-.215)))
 n/=np.maximum(.0001,np.linalg.norm(n,axis=-1,keepdims=True))
 delta=n*(h*.0067)[:,None]
 return delta,np.column_stack([1.+col,.5+.491*np.clip(hi*mask,-1.,1.),mask]).astype('f')
def weight(t,keys,x,y):
 k=node(t,'ShaderNodeValue',x,y);k.label='Light over creased wool'
 for f,v in keys:
  k.outputs[0].default_value=v
  k.outputs[0].keyframe_insert(data_path='default_value',frame=f,group=k.label)
 return k.outputs[0]
def tailor(sc,k,keys,scale=1.):
 # Assign geometry and color only to the selected upper body. The cast members still share their base meshes.
 desc=company()[k]
 o=sc.objects[desc['name']]
 with np.load(ROOT/'geometry'/'people'/(desc['key']+'.npz')) as q:
  delta,pigment=texture(q,desc['key'],k)
  slots=list(q['materials'])
 assert len(o.data.vertices)==len(delta)
 tag=TAG+' '+str(k)
 fill(o,tag,pigment)
 morph(o,delta*scale,'Jersey • gathering '+str(k),'Tension '+str(k),keys)
 for name in ('cloth','logo'):
  if name not in slots:continue
  pivot=o.material_slots[slots.index(name)]
  mat=pivot.material
  if pivot.link=='DATA':pivot.link='OBJECT';pivot.material=mat
  if mat.users>1:mat=mat.copy();mat.name='Wet jersey • '+str(k)+' '+name;pivot.material=mat
  t=mat.node_tree
  mx=max(q.location.x for q in t.nodes)+408.
  attr=node(t,'ShaderNodeAttribute',mx-1041,-1933,attribute_name=tag)
  damp,depth,margin=axes(t,attr.outputs['Vector'],mx-821,-1867)
  w=weight(t,keys,mx-802,-2211)
  for j,b in enumerate(q for q in list(t.nodes) if q.type=='BSDF_PRINCIPLED'):
   y=370-1742*j
   base=current(b.inputs['Base Color'])
   connect(t,b,'Base Color',rgb(t,'MULTIPLY',base,damp,w,mx+36,y-112))
   sock=b.inputs['Normal']
   micro=bump(t,depth,.0174,calc(t,'MULTIPLY',w,.89,x=mx-241,y=y-411),mx+39,y-354,current(sock) if sock.links else None)
   connect(t,b,'Normal',micro);b.location.x=mx+399
  for q in t.nodes:
   if q.type=='OUTPUT_MATERIAL':q.location.x=mx+1289
   if q.type=='MIX_SHADER':q.location.x=mx+991
 return k
def highdiver(k,p):
 f=p.frame
 # The relaxed wrists trail the arms. The toes come together a beat later.
 if k==444:
  a=arc(f,814.,820.3,824.,831.4)
  b=arc(f,818.65,826.14,829.8,836.)
  p.add('Hand.R',xq(-6.97*a+5.9*b) @ yq(2.*a+7.45*b) @ zq(-7.36*a))
  p.add('Hand.L',xq(4.58*a-3.32*b) @ yq(-7.08*a-3.2*b) @ zq(3.63*a))
  p.add('Foot.R',xq(4.*a+5.*b) @ yq(1.4*b))
  p.add('Foot.L',xq(-2.37*a+3.4*b) @ yq(-3.6*a))
  return
 if k==556:
  a=arc(f,767.,790.,817.,840.)
  # Keep the shading hand at the temple as the whole trunk leans to one side.
  p.body(-5.67*a,2.46*a,-7.18*a)
  p.blink(33.37,squint=.094*a)
 if k==557:
  a=arc(f,759.,778.,788.,804.)
  b=arc(f,806.,818.,825.,841.)
  p.body(9.13*a+8.46*b,9.3*a+6.*b,6.45*a-2.4*b)
  p.turn(33.,7.1,-6.8,a)
  p.eyes(13.,1.,a)
  p.glance(-9.*b,4.4*b,5.7*b)
  p.shrug(1,3.17*b,1.*b)
  p.blink(33.145)
 if k==558:
  # The life saver is scanning the surface below the board.
  v=arc(f,753.,774.,821.41,838.3)
  a=arc(f,749.,770.,841.,876.)
  c=arc(f,779.,804.7,826.,852.)
  p.body(24.8*v-10.*c,10.3*a+5.35*c,6.4*v)
  p.turn(26.-44.*c,-8.-4.*pulse(f,796.,7.4),-3.4+7.31*c,a)
  p.eyes(7.-21.*arc(f,775.,793.,828.,852.),-3.6,a)
  p.free_arm(1,6.3,5.6,c)
  p.shrug(-1,5.271*c,-2.3*c)
  p.blink(32.7,34.67)
 if k==559:
  # These two keep talking through takeoff. One notices the flight first.
  a=arc(f,760.,780.,816.,829.)
  b=arc(f,758.,782.,819.47,835.5)
  p.body(-36.9*b,7.82*b,-5.43*b)
  p.turn(-50.,4.8+4.22*pulse(f,797.,7.)-6.3*pulse(f,811.,3.4),-7.,a)
  p.eyes(-13.,-1.4,arc(f,752.,776.,812.,818.4))
  p.jaw(3.2*pulse(f,804.,2.6)+4.33*pulse(f,809.,2.4))
  p.blink(32.81)
 if k==560:
  a=arc(f,758.,771.,795.,811.)
  b=arc(f,784.,802.,829.,849.)
  p.body(-11.4*a+5.*b,6.13*a-4.*b,-6.3*a+5.1*b)
  p.turn(2.7,-5.9,-7.,a)
  p.glance(-7.5*b,-6.9*b,6.1*b)
  p.jaw(3.3*pulse(f,786.,6.4))
  p.blink(32.586,34.47)
def apply(sc):
 for k in (556,557,558,559,560,444):
  play(sc,k,(746,882),highdiver)
 for k in (556,557,558,559,560,444,581,582,583,584):
  shade={556:(.871,.859,.808),557:(1.063,.982,.976),558:(.943,.876,.797),559:(.957,1.017,1.027),560:(.956,.924,.936),444:(.959,.968,.937),581:(.923,.915,.904),582:(1.039,1.037,1.038),583:(.952,.921,.866),584:(.976,.991,1.023)}[k]
  # Keep the generated light breakup concentrated where highlights are strongest.
  o=actor(sc,k)
  if k!=444:skin(o,k,(743,767),shade,.67)
  tailor(sc,k,[(1,0.),(737,0.),(766,1.),(1441,1.)],1.05 if k!=444 else .669)
 sc.frame_set(1);bpy.context.view_layer.update()
 return 10
