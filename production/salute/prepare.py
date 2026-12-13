from pathlib import Path
import bpy,sys,numpy as np,json
from mathutils import Vector as V
here=Path.cwd();sys.path.insert(0,str(here))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=24;s.frame_end=1440
cam='Tide • continuous tour'
with bpy.data.libraries.load(str(here/'scene'/'DELTA.blend'),link=False) as (a,b):
 want=[cam]+[n for n in a.objects if '252' in n]
 print('Wanted',len(want),len(set(want)),flush=True)
 b.objects=want
for o in b.objects:
 s.collection.objects.link(o)
 print(o.name,o.type,[m.name for m in o.modifiers],flush=True)
 if o.type=='MESH':
  m=o.data; print(len(m.vertices), list(o.keys()),[(a.name,a.data_type) for a in m.attributes],m.shape_keys and len(m.shape_keys.key_blocks))
 if o.type=='ARMATURE':
  print(list(o.pose.bones.keys()),len(o.animation_data.action.fcurves))
  for f in (o.animation_data.action.fcurves[:1]+[x for x in o.animation_data.action.fcurves if any(w in x.data_path for w in ('LeftArm','Neck','RightShoulder'))]):
   print(f.data_path,f.array_index,len(f.keyframe_points),f.range(),f.keyframe_points[0].interpolation)
s.camera=s.objects[cam]
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
s.frame_set(146)
bpy.ops.wm.save_as_mainfile(filepath=str(here/'salute'/'initial.blend'),compress=False)
