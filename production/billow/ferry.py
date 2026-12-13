from pathlib import Path
import bpy, numpy as np,sys
R=Path.cwd()
sys.path[:0]=[str(R),str(R/'hydraulics'),str(R/'billow')]
from riderweight import BODY,DETAIL
import native
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
sc.frame_end=1440
with bpy.data.libraries.load(str(R/'scene'/'TOWER.blend'),link=False) as (a,b):
 print('Surface', [x for x in a.objects if ('slide' in x.lower() or 'tobog' in x.lower() or 'chute' in x.lower()) and '• ' in x][:32],flush=True)
 b.objects=[BODY,DETAIL]
for o in b.objects:sc.collection.objects.link(o)
arm=bpy.data.objects[BODY].parent
sc.collection.objects.link(arm)
for ob in b.objects:
 print(ob.name,len(ob.data.vertices),[m.name for m in ob.modifiers],len(ob.vertex_groups))
print('Armature',arm.name,'keys',len(arm.animation_data.action.fcurves),[pb.name for pb in arm.pose.bones])
for c in arm.animation_data.action.fcurves:
 if c.array_index==0 and any(x in c.data_path for x in ('Lids','Head','Lumbar','Hand','Jaw','Chest')):
  print(c.data_path,len(c.keyframe_points),np.round([c.evaluate(f) for f in range(704,731,3)],3))
ng=bpy.data.objects[BODY].modifiers['Expression'].node_group
print('Expressions',[(n.name,n.label) for n in ng.nodes if n.bl_idname=='ShaderNodeValue'])
sc.frame_set(718)
bpy.ops.wm.save_as_mainfile(filepath=str(R/'billow'/'rig.blend'),compress=False)
