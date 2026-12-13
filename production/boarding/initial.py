"""Read positions, scale and actions for the young men in line by the springboard."""
from pathlib import Path
import bpy,sys,numpy as np,json
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
here=Path.cwd();sys.path.insert(0,str(here))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=24;s.frame_end=1440
info=json.load(open('geometry/perf/deck.json'))
who={q['seed']:q['name'] for q in info['people'] if 533<=q['seed']<=544 and q['seed']!=539}
want=[*who.values(),*['Sea bathing • '+str(k) for k in who]]
cam='Tide • continuous tour'
sky='Maritime sky • cool fill'
with bpy.data.libraries.load(str(here/'scene'/'TOWER.blend'),link=False) as (a,b):
 want += [cam,'Pacific • afternoon']
 b.objects=want
 b.worlds=[sky]
for o in b.objects:s.collection.objects.link(o)
for n in who.values():
 o=s.objects[n].parent
 if o.name not in s.objects:s.collection.objects.link(o)
s.camera=s.objects[cam];s.world=b.worlds[0]
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
for it in bpy.data.images:
 if it.packed_file:
  it.filepath_raw='//Packed/'+Path(it.filepath).name
  for a in it.packed_files:a.filepath=it.filepath
def proj(p):
 u,v,z=world_to_camera_view(s,s.camera,p);return round(u*3840.),round(2160.*(1.-v))
for f in (356,375,387,391,397,402,412,424):
 s.frame_set(f)
 for k,n in who.items():
  a=s.objects[n].parent;h=a.matrix_world@a.pose.bones['Head'].head
  print('POSE',f,k,*proj(h),*(round(i,3) for i in h),f'{a.scale[0]:.3f}',len(a.animation_data.action.fcurves),flush=True)
s.frame_set(391)
bpy.ops.wm.save_as_mainfile(filepath=str(here/'boarding'/'deck.blend'),compress=False)
