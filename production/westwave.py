"""Broken foam and the dark lip of the water as waves run up the ledge behind the glass."""
from finishes import *
from splash import axes
from surface import prop_time
from wetwool import fill
def wash(sc):
 o=sc.objects['Pacific • ocean swell breaking toward shore']
 me=o.data
 with np.load(ROOT/'coast'/'tideline.npz') as v:
  a=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',a.ravel())
  assert np.max(abs(a[:,:2]-v['xy']))<.002
  fill(o,'Surf distance',v['d'])
 m=me.materials[0];t=m.node_tree
 b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
 orig=b.inputs['Emission Color'].links[0].from_socket
 coord=next(n for n in t.nodes if n.type=='NEW_GEOMETRY').outputs['Position']
 attr=node(t,'ShaderNodeAttribute',-1911,-999,attribute_name='Surf distance')
 shore,close,crest=axes(t,attr.outputs['Vector'],-1579,-1138)
 u=node(t,'ShaderNodeVectorMath',-2071,-1532,operation='ADD')
 connect(t,u,0,coord);prop_time(u.inputs[1],(0.,0.,0.),(-116.,-37.,0.))
 salt=noise(t,u,.429,4.77,.633,-1756,-1558,w=.367);prop_time(salt.inputs['W'],.32,18.53)
 hair=noise(t,u,4.756,3.02,.591,-1756,-1996,w=.51);prop_time(hair.inputs['W'],.12,32.18)
 small=calc(t,'MULTIPLY_ADD',salt,.727,calc(t,'MULTIPLY',hair,.271,x=-1311,y=-1983),x=-1071,y=-1616)
 noise0=calc(t,'MULTIPLY_ADD',small,1.34,-.353,x=-825,y=-1589)
 Z=vec(t,'DOT_PRODUCT',coord,(0,0,1),-2019,-2535)
 wavetop=calc(t,'MULTIPLY_ADD',Z,.361,1.193,x=-1684,y=-2471)
 spray=calc(t,'ADD',noise0,wavetop,x=-1298,y=-2163)
 undertow=calc(t,'MULTIPLY',spray,crest,x=-891,y=-2346)
 bank=calc(t,'MULTIPLY_ADD',spray,1.175,.134,x=-542,y=-1686)
 arc=calc(t,'MULTIPLY',shore,bank,x=-268,y=-1587)
 force=calc(t,'MULTIPLY_ADD',undertow,.424,arc,x=54,y=-1598)
 mask=ramp(t,force,[(0.,.0),(.254,.014),(.448,.122),(.613,.437),(.793,.829),(.94,.961),(1.,1.)],293,-1468,'EASE')
 for n in t.nodes:
  if n.type in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL'):n.location.x+=1364
 water=rgb(t,'MULTIPLY',orig,(.54,.64,.687),close,914,722)
 surface=rgb(t,'MIX',water,(4.574,4.981,5.285),mask,1263,809)
 connect(t,b,'Emission Color',surface)
 o['Surf']='Foam aeration uses the distance to each rock at mean tide, the local water height and wind-borne fragments. The wet lip lies in partial shade.'
 return o
def glazing():
 # The putty and most exposed panes hold more moisture. Light from the sky remains directional.
 n=0
 for m in bpy.data.materials:
  if not m.name.startswith('Mist and crystallized salt'):continue
  n+=1
  t=m.node_tree
  a=next(b for b in t.nodes if b.type=='MIX_SHADER' and b.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT' and b.inputs[2].links[0].from_node.type=='BSDF_PRINCIPLED')
  k=a.inputs[0].links[0].from_socket
  fc=node(t,'ShaderNodeValue',-2297,1711)
  fc.label='West window clearance'
  for f,v in [(1,1.),(414,1.),(470,0.),(1039,0.),(1065,1.),(1440,1.)]:
   fc.outputs[0].default_value=v;fc.outputs[0].keyframe_insert(data_path='default_value',frame=f,group='Pacific window')
  # Light tonal smearing from hand-cleaning the centre of the early panes.
  uv=node(t,'ShaderNodeTexCoord',-2169,1259).outputs['UV']
  center=vec(t,'DISTANCE',uv,(.53,.484,0.),-1889,1292)
  clear=ramp(t,center,[(0.,.571),(.213,.608),(.431,.813),(.495,.93),(.641,1.)],-1633,1299,'B_SPLINE')
  shade=calc(t,'MULTIPLY',k,clear,x=-773,y=1212)
  v=calc(t,'MULTIPLY_ADD',fc,calc(t,'SUBTRACT',shade,k,x=-463,y=1396),k,x=-112,y=1297)
  connect(t,a,0,v)
  t.animation_data.action.name=m.name+' • exterior'
 assert n==4,n
def apply(sc):
 wash(sc);glazing()
 return 4
