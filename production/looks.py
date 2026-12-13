"""Animation of brow, eyelid, smile and finger flexion. Small position changes in the body's own space."""
from wetwool import fill
from splash import start_nodes,output,named
from finishes import *
import json
from cabinet import NEAR
def track(t,a,label,x,y):
 z=node(t,'ShaderNodeValue',x,y);z.label=label
 for f,v in a:
  z.outputs[0].default_value=float(v)
  z.outputs[0].keyframe_insert(data_path='default_value',frame=f,group=label)
 return z.outputs[0]
def apply(sc):
 stats={}
 for k,r in json.loads((NEAR/'looks.json').read_text()).items():
  src=np.load(NEAR/('liveliness'+k+'.npz'))
  base='Palms '+k;flex='Expression '+k
  title='Small movements • '+k
  t,p=start_nodes(title)
  sel=track(t,r['times'],'Expression',-1368,105)
  relax=track(t,[(1,0.),(440 if r['first'] else 581,0.),(495 if r['first'] else 622,1.),(1440,1.)],'Fingers',-1362,-580)
  def prop(name,y):
   v=node(t,'GeometryNodeInputNamedAttribute',-1369,y,data_type='FLOAT_VECTOR')
   connect(t,v,'Name',name);return v
  face=vec(t,'SCALE',prop(flex,463),sel,-998,482)
  hand=vec(t,'SCALE',prop(base,-159),relax,-1001,-62)
  dv=vec(t,'ADD',face,hand,-737,343)
  m=node(t,'GeometryNodeSetPosition',-406,741)
  connect(t,m,'Geometry',p);connect(t,m,'Offset',dv);output(t,m,-85,811)
  t.animation_data.action.name=title
  for piece,n in [('body',r['name']),('trim',r['extra'])]:
   ob=bpy.data.objects[n]
   assert len(ob.data.vertices)==len(src[piece]),(k,n)
   fill(ob,flex,src[piece]);fill(ob,base,src[piece+'base'])
   mod=ob.modifiers.new('Expression','NODES');mod.node_group=t
   if hasattr(ob.modifiers,'move'):ob.modifiers.move(len(ob.modifiers)-1,0)
   else:
    with bpy.context.temp_override(object=ob,active_object=ob):
     bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0)
   if int(k) in [546,548,556,557,558,579,580,581,582,583,584,134,135,136,141,622,623]:ob.cycles.use_deform_motion=True
  stats[k]=t
 print('Nuances on',len(stats),'foreground pairs',flush=True)
 return stats
