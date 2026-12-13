import bpy,sys,os,time
from pathlib import Path
root=Path(__file__).parent.resolve()
sys.path.insert(0,str(root))
from impact import native
from spindrift import _read
from time import perf_counter
start=perf_counter()
mode=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
with bpy.data.libraries.load(str(root/'scene'/'ARCH.blend'),link=False) as (a,b):
 b.objects=[n for n in a.objects if n.startswith((native.SPRAY,native.SHEET))]
 b.node_groups=[n for n in a.node_groups if n.startswith('Surface • dive')]
 b.images=[n for n in a.images if n.startswith(native.FLOW)]
print('DETAIL',len(b.objects),list(b.node_groups),list(b.images),flush=True)
for o in b.objects:sc.collection.objects.link(o)
for g in b.node_groups:g.use_fake_user=True
print(native.apply(sc,mode),flush=True)
native.verify(sc,mode)
for f in [417,422,429,434,439,448,451,455,458,465,470,472]:
 sc.frame_set(f)
 dg=bpy.context.evaluated_depsgraph_get()
 item=sc.objects[native.SPRAY+'%04d'%f].evaluated_get(dg)
 print('evaluated',f,len(item.data.vertices),len(item.data.polygons),round(perf_counter()-start,3),flush=True)
print('Ready',flush=True)
