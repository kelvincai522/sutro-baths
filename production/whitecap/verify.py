from pathlib import Path
import bpy,sys,numpy as np
d=Path.cwd()
sys.path[:0]=[str(d),str(d/'whitecap')]
import spindrift as sd,trail
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
from whitecap import native
with bpy.data.libraries.load(str(d/'scene'/'DAWN.blend'),link=False) as (a,b):
 b.objects=[native.SOURCE,trail.WATER]
 b.materials=[sd.WET]
for o in b.objects:sc.collection.objects.link(o)
print('Subset',len(sc.objects),flush=True)
print('Geometry',native.apply(sc,tag),flush=True)
print('Review',native.verify(sc,tag),flush=True)
pool=sc.objects[trail.WATER]
def evaluate(f):
 sc.frame_set(f)
 dg=bpy.context.evaluated_depsgraph_get()
 o=pool.evaluated_get(dg)
 p=sd._read(o.data.vertices)
 a=o.data.attributes['wash']
 v=np.empty(len(p),'f');a.data.foreach_get('value',v)
 return np.stack([p[:,2],v])
for f in [231,232,238,251,285,310,312,335,367,389,390]:
 for m in list(pool.modifiers)[-3:]:m.show_viewport=False
 old=evaluate(f)
 for m in list(pool.modifiers)[-3:]:m.show_viewport=True
 new=evaluate(f)
 active=[o for o in bpy.data.collections[native.HOLD].objects if not o.hide_render]
 inside=f>=232 and f<=389
 assert len(active)==(2 if inside else 0)
 delta=new-old
 height=float(np.max(np.abs(delta[0])))
 print(f,len(active),np.count_nonzero(delta[0]),round(height,6),np.round(delta[1].min(),6),np.round(delta[1].max(),6),flush=True)
 if inside:
  assert height>0. and height<.07
  assert np.min(delta[1])>-.00001
 else:assert (delta==0.).all()
print('Passed',flush=True)
