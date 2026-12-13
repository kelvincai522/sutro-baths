"""Load two chute simulations. All sample clocks have been converted back to film time."""
import bpy
from pathlib import Path
from rushing import pool83,pool449
from hydraulics import native as north
root=Path(__file__).resolve().parent
slides={83:pool83,449:pool449}
def capture(label,k):
 return root/'cache'/(label+str(k))/'packed'
def apply(sc,label):
 assert north.NAME in sc.objects
 o=[]
 for k,mod in slides.items():
  assert mod.NAME not in sc.objects
  ob=mod.install(sc,capture(label,k))
  o.append((ob.name,len(ob.data.vertices)))
 return o
def verify(sc,label,full=False):
 bank=[]
 for k,m in slides.items():
  base=capture(label,k)
  m.verify(sc,base)
  assert all(l.is_valid for l in sc.objects[m.NAME].modifiers[m.NAME2].node_group.links)
  frames=[650,655,656,660,665,666,670,683,695,711,716,718,719,720,721,722,723,724,726,729,744,758,767,774,777,778,780] if full else [655,665,683,711,716,722,726,767,778]
  for v in frames:
   f=v+m.OFFSET
   for dt in ((-.164,0.,.164) if v in (716,722) or full and v in (718,724) else (0.,)):
    m.confirm(sc,base,f,dt,True)
    dg=bpy.context.evaluated_depsgraph_get()
    for stored in [north,pool83,pool449]:
     if stored==m:continue
     assert len(sc.objects[stored.NAME].evaluated_get(dg).data.vertices)==0
    bank.append(f)
  for name in ('Live water • sheet on the bronze','Live water • broken streamers','Chute • stretched water'):
   tree=bpy.data.materials[name].node_tree
   nd=tree.nodes[m.LIVE].outputs[0]
   fc=tree.animation_data.action.fcurves.find(nd.path_from_id('default_value'))
   assert fc and fc.evaluate(722+m.OFFSET)==1. and fc.evaluate(650+m.OFFSET)==0. and fc.evaluate(780+m.OFFSET)==0.
 sc.frame_set(1)
 print('Two runs',len(bank),'samples checked',flush=True)
 return len(bank)
