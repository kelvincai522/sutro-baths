from pathlib import Path
import bpy,sys,numpy as np,json
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
here=Path.cwd();sys.path[:0]=[str(here/'windows'),str(here)]
import stonewall
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=24;s.frame_end=288
with bpy.data.libraries.load(str(here/'scene'/'SURGE.blend'),link=False) as (a,b):
 names=list(a.objects)
 Path('riprap/labels.txt').write_text('\n'.join(names))
 print('Worlds',list(a.worlds),'Lights',list(a.lights),'camera',list(a.cameras),flush=True)
 want=[n for n in names if n==stonewall.FIELD or 'Cliff House' in n or 'afternoon' in n or 'sun' in n.lower() or 'station' in n.lower() or n.startswith(('Slabs along','Fractures •','North of the point •','Scree •','Southward spur','Across the crown','Point Lobos • the lee'))]
 print('want',want[:12],flush=True)
 b.objects=want;b.worlds=list(a.worlds)
for o in b.objects:
 s.collection.objects.link(o)
 if o.type=='CAMERA':s.camera=o
if b.worlds:s.world=b.worlds[0]
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
for it in bpy.data.images:
 if it.packed_file:
  it.filepath_raw='//Packed/'+Path(it.filepath).name
  for a in it.packed_files:a.filepath=it.filepath
s.frame_set(121)
ob=s.objects[stonewall.FIELD]
print('Field',len(ob.data.vertices),list(ob.keys()),len(bpy.data.collections[stonewall.SCANS].objects))
print('Setup',s.camera,s.world,len(s.objects),len(bpy.data.images))
print('Mods',[(m.name,m.type) for m in ob.modifiers])
np.savez_compressed('riprap/field.npz',**dict(zip(('pos','i','scale','euler'),stonewall.pack._field(ob.data))))
bpy.ops.wm.save_as_mainfile(filepath=str(here/'riprap'/'initial.blend'),compress=False)
