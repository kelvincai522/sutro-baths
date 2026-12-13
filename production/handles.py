"""The last finger lets go of the loaded ring, just before the shoulder drops."""
from finishes import *
from splash import start_nodes,output
from cabinet import NEAR
def morph(obj,data,label,channel,moments):
 mesh=obj.data;tag=channel
 assert len(data)==len(mesh.vertices)
 if tag not in mesh.attributes:
  a=mesh.attributes.new(name=tag,type='FLOAT_VECTOR',domain='POINT')
  a.data.foreach_set('vector',np.ascontiguousarray(data,dtype='f').ravel());mesh.update()
 g,feed=start_nodes(label)
 t=node(g,'GeometryNodeInputNamedAttribute',-1328,471,data_type='FLOAT_VECTOR')
 connect(g,t,'Name',tag)
 gain=node(g,'ShaderNodeValue',-1303,98)
 for f,v in moments:
  gain.outputs[0].default_value=v
  gain.outputs[0].keyframe_insert(data_path='default_value',frame=f,group=label)
 gain.label=channel
 dv=vec(g,'SCALE',t,gain,-1048,412)
 vary=node(g,'GeometryNodeSetPosition',-681,822)
 connect(g,vary,0,feed);connect(g,vary,'Offset',dv)
 output(g,vary,-301,783)
 g.animation_data.action.name=label
 mod=obj.modifiers.new(label,'NODES');mod.node_group=g
 if hasattr(obj.modifiers,'move'):obj.modifiers.move(len(obj.modifiers)-1,0)
 else:
  with bpy.context.temp_override(object=obj,active_object=obj):
   bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0)
 return g
def grip(sc,early=False):
 obj=bpy.data.objects['The flying rings  ·  443']
 if early:k=[(1,1.)]
 else:k=[(1,0.),(442,0.),(476,1.)]
 data=np.load(NEAR/'clench.npy')
 k.extend([(594.2,1.),(595.61,.851),(596.55,.435),(597.94,.065),(598.422,0.),(1440,0.)])
 t=morph(obj,data,'Loaded rings • finger release','Flexors',k)
 obj['Detail']='Independent grip for each palm at the lower curve of the paired timber rings. The thumbs oppose the fingers. The shoulder follows the release.'
 print('Grip on the rings',np.linalg.norm(data,axis=1).max(),len(data),flush=True)
