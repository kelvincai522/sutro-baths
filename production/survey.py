import bpy,sys,json
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'scene'/'BRINE.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene;sc.frame_set(808)
ms={m.name:dict(users=m.users,pri=sum(n.type=='BSDF_PRINCIPLED' for n in m.node_tree.nodes),nodes=len(m.node_tree.nodes)) for m in bpy.data.materials if m.users and m.use_nodes}
obs={}
for o in sc.objects:
 if o.type!='MESH':continue
 mat=[m.material.name if m.material else 'X' for m in o.material_slots]
 c=o.users_collection[0].name
 z=np.array(o.bound_box)
 obs[o.name]=dict(C=c,mat=mat,size=[len(o.data.vertices),len(o.data.polygons)],box=[z.min(0).round(3).tolist(),z.max(0).round(3).tolist()],mods=[m.name for m in o.modifiers],loc=list(o.location),attr=[a.name for a in o.data.attributes])
(root/'logs'/'brine-info.json').write_text(json.dumps(dict(materials=ms,objects=obs,group=[c.name for c in bpy.data.collections],sun=[dict(name=l.name,type=l.type,energy=l.energy,angle=getattr(l,'angle',None)) for l in bpy.data.lights]),indent=1))
