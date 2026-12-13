from pathlib import Path
import sys,time,bpy
here=Path(__file__).resolve().parent
root=here.parent
sys.path[:0]=[str(root),str(here)]
from rushing.both import apply,verify,north
from breakwater import BED,VEIL
from alongbrass import WATER
start=time.perf_counter()
args=sys.argv[sys.argv.index('--')+1:]
label=args[0]
asset=here/'cache'/(label+'.blend')
if 'read' in args:
 bpy.ops.wm.open_mainfile(filepath=str(asset),load_ui=False,use_scripts=False)
 sc=bpy.context.scene
else:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 with bpy.data.libraries.load(str(root/'scene'/'CURL.blend')) as (a,b):
  b.objects=[BED,VEIL,WATER,north.NAME]
 for ob in b.objects:
  sc.collection.objects.link(ob)
  print(ob.name,len(ob.data.vertices),[m.name for m in ob.data.materials],flush=True)
 print('Elapsed',round(time.perf_counter()-start,2),flush=True)
 sc.render.fps=24;sc.frame_end=1440
 print(apply(sc,label))
 for rec in north.read(root/"hydraulics"/"cache"/"skim"/"packed")["files"]:
  im=bpy.data.images[rec["file"]]
  assert Path(im.filepath).name==rec["file"] and im.packed_file
  target="//Packed/"+rec["file"]
  for part in im.packed_files:part.filepath=target
  im.filepath_raw=target
 sc.frame_set(652)
 bpy.ops.wm.save_as_mainfile(filepath=str(asset),compress=False)
verify(sc,label,True)
old=root/'hydraulics'/'cache'/'skim'/'packed'
north.verify(sc,old)
for f in [656,695,716,722,777]:
 north.confirm(sc,old,f,0.,True)
print('Check complete',round(time.perf_counter()-start,2),'s.',flush=True)
