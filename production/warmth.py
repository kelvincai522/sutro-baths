"""Facial relief, changes of colour across the face and a second curve over the iris."""
import bpy,numpy as np
from finishes import node,connect,calc,vec,ramp,rgb,bump,noise
from reply import glide
from countenance import sat,values,mask,MODELS
from splash import start_nodes,output
from wetwool import fill
from bristles import ACTIVE,SS
KEY='Natural variation • under the eaves'
VOLUME='Mouth • at rest'
ZONE='Sun and shade'
FLUSH='Skin • local colour'
PEOPLE=(137,138,141,142)
def faces(o,k):
 q=np.load(MODELS/(SS[str(k)]['key']+'.npz'))
 ex,ey,ez,mx,my,mz,_,age=values(q,k)[:8]
 mm=(ez-mz)/72.
 p=q['v'].astype('d');X,Y,Z=((p-[0.,ey,ez])/mm).T
 V=(p[:,1]-my)/mm
 side=np.tanh(X/9.)
 s=abs(X);a=ex/mm
 def pad(x,wx,z,wz):
  return np.exp(-((s-x)/wx)**2-((Z-z)/wz)**2)
 skin=np.zeros(len(p))
 skin[mask(q,'skin')]=1.
 skin*=sat((Z+139.)/17.)*sat((65.-Z)/14.)*sat((94.-s)/6.)
 front=skin*sat((24.-Y)/31.)
 sun=pad(48.,20.,-32.4,18.1)*front*(1.+side*(.28 if k in (137,142) else -.25))
 ear=pad(81.,21.,-26.,29.)*skin*sat((Y-36.)/26.)
 lip=pad(8.,18.,-69.,8.1)*front
 sinuses=pad(18.,6.,-40.4,7.4)*front
 nasal=pad(7.,19.,-38.,12.)*front
 expression=pad(30.77-.52*(Z+61.7),3.5,-58.,13.4)*front
 pin=pad(28.5,5.1,-71.6,5.4)*front
 # Restrained shadows at the edge of the eye socket, lower lid crease and temple fold.
 axis=Z-1.44-.128*(s-a)
 lid=pad(a+1.,17.6,-5.+.006*(s-a)**2,2.48)*front
 rim=pad(a+1.16,15.,8.1+.012*(s-a)**2,2.1)*front
 pouch=pad(a+3.,19.,-11.3+.014*(s-a)**2,4.95)*front
 crow=pad(a+21.,9.6,-1.37-.25*(s-a-20.),1.75)*front
 brow=pad(a,20.,13.7,4.74)*front
 temple=pad(67.,14.,1.,31.)*front
 c=pad(38.,22.,-33.,23.)*front
 cheek=pad(23.,18.,-16.8,14.6)*front
 glint=(.38*cheek+.581*nasal+.306*lip+.132*c+.495*lid)
 beard=np.zeros_like(s)
 chin=pad(9.,35.,-100.,17.)*front
 if k==142:
  beard=front*(.913*pad(51.,26.,-73.,26.)+.72*pad(58.,16.,-61.,23.)+.812*chin+.851*pad(23.,20.,-89.,11.8))
  beard*=1.-.96*lip
 tintB=pad(12.,9.,-32.,10.)*front
 mottled=.19*sun+.17*sinuses+.293*ear+.087*nasal+.317*lid+.223*rim+.139*pin
 drop=.157*lid+.125*rim+.077*brow+.14*temple+.116*pin
 drop+=age*(.365*expression+.256*pouch+.213*crow+.08*sinuses)
 wet=pad(8.,22.,-70.,9.2)*front
 drop+=.255*pad(11.,14.,-79.,3.5)*front
 glaze=age*.035*c
 white=(.029*nasal+.021*cheek)*(1.-mottled)
 tone=np.column_stack((1.+white-.175*mottled-.924*drop-.178*beard-.089*wet+.023*lip,
                       1.+white-.806*mottled-.794*drop-.11*beard+.052*wet,
                       1.+white-.733*mottled-.506*drop-.047*beard+.093*wet))
 tone=np.clip(tone,.365,1.1)
 fill(o,FLUSH,tone)
 fill(o,ZONE,np.column_stack((front,beard,glint)))
 # Upper lip rolls back to meet the natural edge of the teeth. The
 # corner is freer to lift and its midline follows a smaller arc.
 if k!=142:
  part=pad(4.1,19.,-64.,8.97)*front*sat((-V-5.2)/9.)
  press=pad(5.,22.,-66.7,11.5)*front*sat((-V-6.)/11.)
  rise=pad(4.,21.,-79.,11.)*front*sat((-V-4.)/10.)
  r,pull={137:(.935,4.44),138:(.792,4.67),141:(.69,1.64)}[k]
  d=np.column_stack((np.tanh(X/17.)*1.2*press,
         pull*part+.673*press-.88*rise,
         -r*part*sat((Z+69.3)/4.)+.32*rise))*mm
  assert abs(d).max()<.006
  fill(o,VOLUME,d)
  n,g=start_nodes(VOLUME+' '+str(k))
  v=node(n,'GeometryNodeInputNamedAttribute',-1148,477,data_type='FLOAT_VECTOR')
  connect(n,v,'Name',VOLUME)
  sw=glide(n,node(n,'ShaderNodeValue',-1147,168),ACTIVE)
  off=vec(n,'SCALE',v.outputs['Attribute'],sw,-887,473)
  b=node(n,'GeometryNodeSetPosition',-637,690)
  connect(n,b,'Geometry',g);connect(n,b,'Offset',off)
  output(n,b,-367,729);n.animation_data.action.name=VOLUME+' '+str(k)
  o.modifiers.new(VOLUME,'NODES').node_group=n
  o.modifiers.move(len(o.modifiers)-1,0)
 o.data.update();o.update_tag()
def weight(t,x,y):
 n=node(t,'ShaderNodeValue',x,y)
 n.label=KEY
 return glide(t,n,ACTIVE)
def gather(t,n):
 return next(t for t in n.inputs if t.is_linked)
def bsdf(m):
 return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def source(n,key):return n.inputs[key].links[0].from_socket
def space(b,t,dx):
 b.location.x+=dx
 out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
 out.location.x+=dx
def skin(m,k):
 assert m.users==1
 t=m.node_tree
 b=bsdf(m);space(b,t,1667)
 col=source(b,'Base Color');baseR=source(b,'Roughness');prev=source(b,'Normal')
 mix=weight(t,1624,-3513)
 warm=node(t,'ShaderNodeAttribute',1373,-1410,attribute_name=FLUSH).outputs['Color']
 zones=node(t,'ShaderNodeAttribute',1371,-1895,attribute_name=ZONE).outputs['Vector']
 fac=node(t,'ShaderNodeSeparateXYZ',1596,-1886);connect(t,fac,'Vector',zones)
 amt=calc(t,'MULTIPLY',mix,fac.outputs[0],x=1842,y=-2002)
 stubble=calc(t,'MULTIPLY',mix,fac.outputs[1],x=1855,y=-2221)
 sheen=calc(t,'MULTIPLY',mix,fac.outputs[2],x=1847,y=-2448)
 ref=node(t,'ShaderNodeTexCoord',1420,-2729)
 scales=np.ptp(np.load(MODELS/(SS[str(k)]['key']+'.npz'))['v'],axis=0)
 uv=vec(t,'MULTIPLY',ref.outputs['Generated'],tuple(map(float,scales)),1683,-2773)
 large=noise(t,uv,58.0,3.57,.519,1951,-2893)
 texture=noise(t,uv,367.4,2.21,.576,1952,-3326)
 pore=noise(t,uv,874.3,2.,.533,1960,-3763)
 vein=ramp(t,large,[(.222,(.787,.637,.587)),(.43,(.957,.891,.844)),(.546,(.996,1.03,1.058)),(.699,(1.092,1.135,1.094))],2248,-2692)
 skin=rgb(t,'MULTIPLY',col,warm,mix,2107,-845)
 skin=rgb(t,'MULTIPLY',skin,vein,amt,2467,-974)
 specmask=ramp(t,texture,[(.16,(.926,.832,.818)),(.38,(.981,.941,.957)),(.65,(1.048,1.074,1.046))],2237,-3277)
 skin=rgb(t,'MULTIPLY',skin,specmask,amt,2692,-887)
 if k==142:
  rough=ramp(t,pore,[(.259,(.288,.342,.394)),(.36,(.657,.725,.775)),(.423,(.898,.925,.948)),(.507,(.968,.978,.987)),(.59,(1.,1.,1.))],2276,-3678)
  skin=rgb(t,'MULTIPLY',skin,rough,stubble,2987,-878)
 connect(t,b,'Base Color',skin)
 strength=calc(t,'MULTIPLY',amt,.264,x=2592,y=-2873)
 shape=bump(t,texture,.00049,strength,2780,-2127,prev)
 shape=bump(t,pore,.000173,strength,3061,-2177,shape)
 connect(t,b,'Normal',shape)
 ra=calc(t,'MULTIPLY_ADD',texture,.295,-.142,x=2872,y=-2971)
 rr=calc(t,'MULTIPLY_ADD',ra,amt,baseR,x=3067,y=-2981)
 rr=calc(t,'MULTIPLY_ADD',sheen,-.104,rr,x=3264,y=-2940)
 connect(t,b,'Roughness',rr)
 m[KEY]=True
def eyes(m,k):
 assert m.users==1
 t=m.node_tree;b=bsdf(m);space(b,t,1637)
 sw=weight(t,213,-1487)
 old=source(b,'Base Color');rr=source(b,'Roughness')
 uv=node(t,'ShaderNodeTexCoord',-822,-1778)
 # Use distance to either centre of the painted iris in its own UV island.
 a=vec(t,'DISTANCE',uv.outputs['UV'],(.70414,.69965,0.),-579,-1632)
 c=vec(t,'DISTANCE',uv.outputs['UV'],(.28829,.28758,0.),-578,-1861)
 dist=calc(t,'MINIMUM',a,c,x=-375,y=-1654)
 h=ramp(t,dist,[(0.,(1.,)*3),(.072,(.673,)*3),(.109,(.21,)*3),(.139,(.007,)*3),(.164,(0.,)*3)],-155,-1820,'B_SPLINE')
 iris=ramp(t,dist,[(.013,(1.,)*3),(.102,(1.,)*3),(.121,(0.,)*3)],-152,-2151,'EASE')
 fac=calc(t,'MULTIPLY',iris,sw,x=327,y=-1899)
 normal=bump(t,h,.000922,sw,715,-1257)
 connect(t,b,'Normal',normal);connect(t,b,'Coat Normal',normal)
 # Different depth in the grey-green and hazel eyes. Keep the pupil dark,
 # with a brighter lower ring and the natural glint from the glazed roof.
 tint={137:(1.55,1.66,1.43),138:(1.72,1.613,1.197),141:(1.51,1.42,1.28),142:(1.816,1.52,1.19)}[k]
 shade=ramp(t,dist,[(.026,(.596,.583,.575)),(.036,(.747,.661,.586)),(.062,tint),(.086,tint),(.104,(.75,.759,.805)),(.116,(.661,.648,.691)),(.136,(1.07,1.04,.996)),(.203,(.863,.798,.76))],765,-1729)
 adjust=rgb(t,'MULTIPLY',old,shade,sw,1235,-435)
 connect(t,b,'Base Color',adjust)
 rough=calc(t,'MULTIPLY_ADD',fac,-.029,rr,x=1327,y=-897)
 rough=calc(t,'MAXIMUM',rough,.083,x=1548,y=-852)
 connect(t,b,'Roughness',rough)
 m[KEY]=True
def apply(sc):
 report={}
 for k in PEOPLE:
  o=sc.objects[SS[str(k)]['name']]
  faces(o,k)
  for i,modify in [(1,skin),(2,eyes)]:modify(o.material_slots[i].material,k)
  report[k]=[len(o.material_slots[i].material.node_tree.nodes) for i in (1,2)]
 return report
def verify(sc):
 for k in PEOPLE:
  o=sc.objects[SS[str(k)]['name']]
  assert FLUSH in o.data.attributes and ZONE in o.data.attributes
  if k!=142:assert VOLUME in o.modifiers
  for i in [1,2]:
   m=o.material_slots[i].material
   assert m[KEY]
   t=m.node_tree
   ref=next(n for n in t.nodes if n.label==KEY)
   b=t.animation_data.action.fcurves.find(ref.outputs[0].path_from_id('default_value'))
   assert b.evaluate(1.)==b.evaluate(847.87)==b.evaluate(848.16)==b.evaluate(1151.25)==b.evaluate(1440.)==0.
   assert b.evaluate(969.)==b.evaluate(1028.)==1.
 return True
