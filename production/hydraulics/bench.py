"""Offline load test with only the slide objects. Keeps other scene data out of memory."""
from pathlib import Path
import bpy,sys,os,time
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent),str(here)]
from native import *
start=time.perf_counter()
args=sys.argv[sys.argv.index('--')+1:]
base=here/'cache'/args[0]/'packed'
asset=base/'bench.blend'
if 'read' in args:
 bpy.ops.wm.open_mainfile(filepath=str(asset),load_ui=False,use_scripts=False)
 sc=bpy.context.scene
else:
 names=[BED,VEIL,alongbrass.WATER]
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 with bpy.data.libraries.load(str(root/'scene'/'SURF.blend')) as (a,b):
  b.objects=names.copy()
 for ob in b.objects:
  sc.collection.objects.link(ob)
  print(ob.name,len(ob.data.vertices),[m.name for m in ob.data.materials],flush=True)
 print('Loading',round(time.perf_counter()-start,2),flush=True)
 sc.render.fps=24;sc.frame_end=1440
 install(sc,base)
 sc.frame_set(652)
 bpy.ops.wm.save_as_mainfile(filepath=str(asset),compress=False)
verify(sc,base)
for f in [650,655,656,660,665,666,670,683,695,711,716,718,719,720,721,722,723,724,726,729,744,758,767,774,777,778,780]:
 for offset in ([-.164,0.,.164] if f in (716,718,722,724) else [0.]):
  confirm(sc,base,f,offset,True)
print('Check complete',round(time.perf_counter()-start,2),'s.',flush=True)
