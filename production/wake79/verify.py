from pathlib import Path
import bpy,sys,numpy as np
d=Path.cwd()
sys.path[:0]=[str(d),str(d/'wake79')]
import spindrift as sd
from wake79 import rebound
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
with bpy.data.libraries.load(str(d/'scene'/'TOWER.blend'),link=False) as (a,b):
 b.objects=[n for n in a.objects if n.startswith(('Sheet • north   ','Drops and bubbles • north   '))]
 b.images=[i for i in a.images if i.startswith('Flow • north')]
 b.materials=[sd.WET]
 b.node_groups=['Surface • north']
for o in b.objects:sc.collection.objects.link(o)
print('Subset',len(sc.objects),[(x.name,x.users) for x in b.images],flush=True)
print('Geometry',rebound.apply(sc,tag),flush=True)
print('Review',rebound.verify(sc,tag),flush=True)
for f in [725,726,727,728,731,734,735,742,750,756,768,773,774]:
 sc.frame_set(f)
 visible=[o for o in sc.objects if not o.hide_render]
 assert len(visible)==(0 if f<726 or f>773 else (1 if f==726 else 2))
 dg=bpy.context.evaluated_depsgraph_get()
 for o in visible:
  e=o.evaluated_get(dg)
  if e.type=='MESH' and len(e.data.vertices):
   row=sd._read(e.data.vertices)
   print(f,o.name.split()[0],len(row),row[:,2].max().round(3))
print('Done',flush=True)
