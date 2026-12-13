from pathlib import Path
import bpy,sys,numpy as np
d=Path.cwd()
sys.path[:0]=[str(d),str(d/'salute')]
import spindrift as sd,trail
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
import turnstroke as transfer
from turnstroke import native
with bpy.data.libraries.load(str(d/'scene'/'DELTA.blend'),link=False) as (a,b):
 b.objects=[native.SOURCE,trail.WATER]
 b.materials=[sd.WET]
for o in b.objects:sc.collection.objects.link(o)
print('Subset',len(sc.objects),flush=True)
print('Geometry',transfer.apply(sc,tag),flush=True)
print('Review',transfer.verify(sc,tag),flush=True)
pool=sc.objects[trail.WATER]
# Compare the re-sampled gravity field with the values used to seed the extra FLIP pass.
l=np.load('salute/level252.npz')
original=np.load('salute/original252.npz')
p=sd._read(pool.data.vertices)
x=np.searchsorted(p[:902,0],l['x']);y=np.searchsorted(p[:902*1550:902,1],l['y'])
v=(y[:,None]*902+x)
assert np.max(abs(p[v,0]-l['x']))<.00001 and np.max(abs(p[v,1]-l['y'][:,None]))<.00001
def evaluate(f):
 sc.frame_set(f)
 dg=bpy.context.evaluated_depsgraph_get()
 o=pool.evaluated_get(dg)
 p=sd._read(o.data.vertices)
 a=o.data.attributes['wash']
 v=np.empty(len(p),'f');a.data.foreach_get('value',v)
 return np.stack([p[:,2],v])
for f in [123,144,145,146,148,158,167,176,194,208,212,213,214,215,221,242]:
 for m in list(pool.modifiers)[-1:]:m.show_viewport=False
 old=evaluate(f)
 if f in l['f']:
  where=f-int(l['f'][0])
  err=np.max(abs(old[0,v]-l['z'][where]))
  print('Wave base',f,err,np.max(abs(old[0,v]-original['z'][where])),flush=True)
  assert err<.000005
 for m in list(pool.modifiers)[-1:]:m.show_viewport=True
 new=evaluate(f)
 active=[o for o in bpy.data.collections[native.HOLD].objects if not o.hide_render]
 inside=f>=146 and f<=213
 assert len(active)==(2 if inside else 0)
 delta=new-old
 height=float(np.max(np.abs(delta[0])))
 print(f,len(active),np.count_nonzero(delta[0]),round(height,6),np.round(delta[1].min(),6),np.round(delta[1].max(),6),flush=True)
 if inside:
  assert height>0. and height<.07
  assert np.min(delta[1])>-.00001
 else:assert (delta==0.).all()
print('Passed',flush=True)
