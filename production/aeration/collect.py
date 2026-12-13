import numpy as np,bpy
from pathlib import Path
root=Path(__file__).resolve().parent
nm='In suspension • microbubbles and shearing trails'
with bpy.data.libraries.load(str(root.parent/'scene'/'TOWER.blend'),link=False) as (src,tgt):
 print([n for n in src.objects if any(k in n.lower() for k in ['suspens','microbubble','bubbles','micro bubble','entrain','airveil','air near','foam']) and not n.startswith('Drops')][:30])
 assert nm in src.objects
 tgt.objects=[nm]
obj=bpy.data.objects[nm]
sc=bpy.context.scene
sc.collection.objects.link(obj)
def read(data,prop='co',d=3):
 v=np.empty(len(data)*d,'f');data.foreach_get(prop,v)
 return v.reshape(len(data),d)
me=obj.data;ks=me.shape_keys
gas=read(me.attributes['Gas'].data,'value',1)[:,0]
pos=read(me.vertices)
vals=np.array([[c.evaluate(float(f)) for c in ks.animation_data.action.fcurves] for f in np.arange(432,505)])
diff=np.stack([read(k.data)-pos for k in list(ks.key_blocks)[1:]])
p=np.einsum('ki,ijl->kjl',vals,diff)+pos
print('Gas',gas.shape,gas.min(),gas.max(),pos.min(0),pos.max(0),'transform',obj.matrix_world)
g=obj.modifiers[-1].node_group
for n in g.nodes:
 print(n.name,n.bl_idname,n.operation if n.type=='MATH' else '...',[(i.name,i.links[0].from_node.name) for i in n.inputs if i.is_linked])
print('Shader',me.materials[0].name,'Shader users',me.materials[0].users)
np.savez(root/'oldgas.npz',p=p.astype('f'),v=pos,gas=gas,d=diff,values=vals.astype('f'))
