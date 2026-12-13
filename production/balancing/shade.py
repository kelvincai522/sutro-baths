from pathlib import Path
import sys,numpy as np,bpy,time
here=Path.cwd();sw=here/'balancing';sys.path[:0]=[str(here),str(sw)]
import footboard as B,perch as P
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.frame_start=1;sc.frame_end=1440;sc.render.fps=24
names=['North tank • catwalk and signage','North and south • shiplap & stiffeners','Tanks • retaining walls, coping and depths','Eastern promenade • doors and veranda','Springboard 8 • ash and canvas','Handrails and access steps','Raised walkways • individual wet redwood planks','Diving gallery • handrail fittings','Countersunk deck nails']
for prefix in ['Arched plate girders','Glazing bars','Horticultural crown glass','Tension network']:
 names.extend([prefix+' • bay '+str(i) for i in [1,2,3]])
with bpy.data.libraries.load(str(here/'scene/DELTA.blend'),link=False) as (a,b):
 b.objects=names
for o in b.objects:
 if not o:continue
 if o.name not in sc.objects:sc.collection.objects.link(o)
for image in bpy.data.images:
 if image.packed_file:
  image.filepath_raw='//Packed/'+Path(image.filepath).name
  for item in image.packed_files:item.filepath=image.filepath
sc.frame_set(1046);dg=bpy.context.evaluated_depsgraph_get()
for o in sc.objects:
 print(o.name,len(o.data.vertices),len(o.data.polygons),o.hide_render,flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(sw/'shade.blend'),compress=False)
