import sys,bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from inlet import native as rain
mode=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
with bpy.data.libraries.load(str(root/'scene'/'WEIR.blend'),link=False) as (a,b):
 b.objects=[n for n in a.objects if any(n.startswith(l+t+'   ') for t in rain.SCHEDULE for l in [rain.SURGE,rain.CLOUD])]
 b.node_groups=[n for n in a.node_groups if n.startswith(('Surface • cove','Surface • launch','Spindrift • entry and recovery'))]
 b.images=[n for n in a.images if n.startswith(('Flow • cove','Flow • launch'))]
for o in b.objects:sc.collection.objects.link(o)
for g in b.node_groups:g.use_fake_user=True
print('Load',len(b.objects),list(b.node_groups),list(b.images),flush=True)
print('Tracks',rain.apply(sc,mode))
rain.verify(sc,mode)
for f in (44,45,48,51,54,60,66,76,85,177,181,186,194,201,215,224):
 sc.frame_set(f)
 dg=bpy.context.evaluated_depsgraph_get()
 u=rain.drops(sc,'cove' if f<120 else 'launch',f).evaluated_get(dg)
 print('evaluated',f,len(u.data.vertices),len(u.data.polygons),flush=True)
print('Ready',flush=True)
