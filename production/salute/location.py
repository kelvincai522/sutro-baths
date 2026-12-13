from pathlib import Path
import bpy,sys,numpy as np,json
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
here=Path.cwd();sys.path.insert(0,str(here))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=24;s.frame_end=1440
cam='Tide • continuous tour'
with bpy.data.libraries.load(str(here/'scene'/'DELTA.blend'),link=False) as (a,b):
 found=list(a.objects)
 want=[cam]+[n for n in a.objects if '| performance' in n and ' · ' in n]
 print('Wanted',len(want),len(set(want)),flush=True)
 b.objects=want
Path('salute/labels.txt').write_text('\n'.join(found))
for o in b.objects:s.collection.objects.link(o)
s.camera=s.objects[cam]
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
actors=[]
for f in (146,157,172,185,200,213):
 s.frame_set(f)
 def world(x):
  u,v,d=world_to_camera_view(s,s.camera,x)
  return [round(u*3840.),round((1.-v)*2160.),round(d,3)]
 for ob in s.objects:
  if ob.type!='ARMATURE' or 'Head' not in ob.pose.bones:continue
  head=ob.pose.bones['Head']
  p=ob.matrix_world@((head.head+head.tail)*.5)
  x,y,d=world(p)
  if d<.1 or x<0 or x>3840 or y<0 or y>2200:continue
  up=world(p+V((0.,0.,.2)))
  if y-up[1]<11:continue
  actors.append(dict(t=f,name=ob.name.split(' | performance')[0],x=x,y=y,dep=d,height=y-up[1],pt=list(p)))
print('Tracked',len(actors),flush=True)
Path('salute/seen.json').write_text(json.dumps(actors,ensure_ascii=False))
