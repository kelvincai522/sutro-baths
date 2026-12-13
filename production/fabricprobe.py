"""Check foreground material sharing and the two stages of the optical wetness pass."""
from pathlib import Path
import sys,bpy
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import onlookers,dilation
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
table=onlookers.company()
import json
table.update({q["seed"]:q for q in json.load(open(root/"geometry/perf/sun.json"))["people"]})
groups=list(range(479,516))+[288,293,294,441,442,443,445]+list(range(535,556))
by={table[k]['name']:k for k in groups if k in table}
by.update({'Sea bathing • '+str(k):-k for k in groups if k in table})
with bpy.data.libraries.load(str(root/'scene'/'CURL.blend'),link=False) as (a,b):
 b.objects=[n for n in a.objects if n in by]
 b.node_groups=[n for n in a.node_groups if n==dilation.SUPPORT]
for o in b.objects:
 sc.collection.objects.link(o)
 if o.parent and o.parent.name not in sc.objects:sc.collection.objects.link(o.parent)
import firstranks,ebb,plunge
from inlet import jersey

import inlet.palette as cotton
t=cotton.apply(sc)
for k,n in jersey.people().items():
 o=sc.objects[n]
 for sl in o.material_slots:
  m=sl.material
  if not m or not m.use_nodes or ('jersey' not in m.name and 'Wool' not in m.name):continue
  tc=m.node_tree;ad=tc.animation_data
  print(k,m.name,m.users,sl.link,ad and ad.action and ad.action.users,[(n.name,round(n.inputs['Distance'].default_value,6),n.label) for n in tc.nodes if n.type=='BUMP'],[n.label for n in tc.nodes if n.type=='VALUE'],flush=True)
