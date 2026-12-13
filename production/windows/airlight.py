"""Afternoon shafts, maritime haze, and the shadow of a passing cloud."""
from outcrop import *
from boil import seconds
def group(drift=.000832):
 t=bpy.data.node_groups.new('Maritime air • through the salt spray','ShaderNodeTree')
 t.interface.new_socket(name='Surface',in_out='INPUT',socket_type='NodeSocketShader')
 t.interface.new_socket(name='Air light',in_out='OUTPUT',socket_type='NodeSocketShader')
 start=node(t,'NodeGroupInput',433,413)
 end=node(t,'NodeGroupOutput',1229,458)
 live=node(t,'ShaderNodeLightPath',-2094,73)
 d=live.outputs['Ray Length']
 focus=calc(t,'SUBTRACT',d,10.31,x=-1741,y=341)
 far=calc(t,'MAXIMUM',focus,0.,x=-1484,y=544)
 v,n=geom(t)
 height=split(t,v,-1765,921)[2]
 low=smooth(t,height,6.,44.,1.,.734,-1471,936)
 a=calc(t,'MULTIPLY',low,far,x=-1186,y=658)
 tr=calc(t,'MULTIPLY',a,-drift,x=-964,y=662)
 trans=calc(t,'EXPONENT',tr,x=-739,y=666)
 loss=calc(t,'SUBTRACT',1.,trans,x=-491,y=666)
 cover=calc(t,'MULTIPLY',live.outputs['Is Camera Ray'],loss,x=-161,y=676)
 shade=rgb(t,'MIX',(.719,.842,1.031),(.935,1.041,1.224),low,-123,123)
 # Low light from the marine boundary layer onto dark rocks.
 # In directions that graze the sea much of the sky is itself in shadow.
 axial=smooth(t,far,172.,336.,0.,.648,-1048,-708)
 wet=smooth(t,height,4.2,19.6,1.,.0,-1062,-1037)
 band=calc(t,'MULTIPLY',axial,wet,x=-731,y=-712)
 shade=rgb(t,'MIX',shade,(.191,.268,.367),band,27,-321)
 k=luminous(t,shade,256,57)
 result=mix(t,cover,start,k,761,574)
 connect(t,end,0,result)
 return t
def on_surface(t,materials):
 count=0
 for m in materials:
  if not m.use_nodes or m.name.startswith(('Across the strait','Steam •','Sea spray •','Cloud •','Salt glass','Roof glass','Pacific • wind','Gull •','Sea smoke')):continue
  tr=m.node_tree
  dest=next((o for o in tr.nodes if o.type=='OUTPUT_MATERIAL' and o.is_active_output),None)
  if dest is None:continue
  a=dest.inputs['Surface']
  if not a.is_linked:continue
  before=a.links[0].from_socket
  # Keep the boundary of image-mapped leaves open.
  target=dest;channel='Surface'
  if m.name.startswith(('Revetment • shrub','Revetment • grass','Revetment • wild')):
   target=before.node;channel=2
   before=target.inputs[2].links[0].from_socket
  x,y=target.location
  air=node(tr,'ShaderNodeGroup',x+99,y+34,node_tree=t)
  target.location.x=x+353
  connect(tr,air,0,before);connect(tr,target,channel,air)
  count+=1
 log(f'Aerial perspective • {count} surfaces')
def cloud(dark=.353,off=(.0,.0,.0)):
 # Soft light through a wind-driven deck. Shadow rays near the azimuth
 # of the sun lose a fraction of the key. The ambient remains cool.
 m,t=mat('Cloud • broken layer above the headland','#cccee3')
 v,n=geom(t)
 sec=seconds(t,-3615,-468)
 wind=vec(t,'SCALE',(3.214,.731,0.),sec,-3094,174)
 uv=vec(t,'SUBTRACT',v,wind,-2796,391)
 p=vec(t,'ADD',uv,off,-2507,367)
 coarse=noise(t,p,.0113,2.66,.493,-2166,673)
 fine=noise(t,p,.0315,3.679,.629,-2139,183)
 dust=calc(t,'MULTIPLY_ADD',fine,.3489,coarse,x=-1698,y=693)
 transmission=smooth(t,dust,.611,.788,1.,1.-dark,-1291,652)
 incoming=node(t,'ShaderNodeNewGeometry',-1617,-81).outputs['Incoming']
 d=vec(t,'DOT_PRODUCT',incoming,tuple(-AXIS),-1206,-139)
 dot=calc(t,'ABSOLUTE',d,x=-939,y=-124)
 weight=smooth(t,dot,.872,.974,.029,1.,-679,-118)
 soft=rgb(t,'MIX',(1.,1.,1.),transmission,weight,-346,571)
 vel=color_shader(t,'Transparent',soft,46,429)
 finish(t,vel,x=327,y=431)
 b=B('Cloud shadow • afternoon breeze',DAY)
 b.flat(-1809.,465.,-1982.,1027.,462.,m)
 q=b.finish()
 for k in ('camera','glossy','diffuse','volume_scatter','transmission'):
  setattr(q,'visible_'+k,False)
def key(dark=.44,drift=.000832,depth=1.):
 bag=set()
 for c in bpy.data.collections:
  if c.name[:2] not in ('01','02','04','05','06','07','08','09','Sp'):continue
  if c.name.startswith('08'):continue
  for obj0 in c.objects:
   if obj0.type=='MESH':
    bag.update(m for m in obj0.data.materials if m is not None)
 bag.update(m for m in bpy.data.materials if m.name.startswith('Revetment • '))
 on_surface(group(drift),sorted(bag,key=lambda m:m.name))
 s=next(l for l in bpy.data.lights if l.type=='SUN')
 s.angle=rad(.653);s.energy=10.457*depth;s.color=(1.,.812,.628)
 bg=next(z for z in scene.world.node_tree.nodes if z.type=='BACKGROUND')
 bg.inputs['Strength'].default_value*=.868
 if dark>0.:cloud(dark)
