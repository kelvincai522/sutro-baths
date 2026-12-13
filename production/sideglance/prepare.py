from pathlib import Path
import sys,bpy,numpy as np,json
from mathutils import Vector as V
c=Path.cwd()
sys.path.insert(0,str(c))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24;s.frame_end=1440
cam='Tide • continuous tour'
extra=['Raised walkways • individual wet redwood planks','Handrails and access steps']
with bpy.data.libraries.load(str(c/'scene'/'DELTA.blend'),link=False) as (a,b):
 choose=[n for n in a.objects if n.split(' |')[0].endswith((' 481',' 602',' 502',' 500',' 501',' 480',' 484',' 514'))]
 print(choose)
 b.objects=[cam]+extra+choose
for o in b.objects:
 s.collection.objects.link(o)
 if o.type=='MESH':
  v=o.data
  print(o.name,len(v.vertices),v.shape_keys and list(v.shape_keys.key_blocks.keys())[:8],[(m.type,m.name,m.show_render,m.show_viewport) for m in o.modifiers])
 if o.type=='ARMATURE':
  print(o.name,len(o.animation_data.action.fcurves),len(o.animation_data.action.fcurves[0].keyframe_points))
s.camera=s.objects[cam]
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
s.frame_set(175)
bpy.ops.wm.save_as_mainfile(filepath=str(c/'sideglance'/'initial.blend'),compress=False)
