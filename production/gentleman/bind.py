import sys
sys.dont_write_bytecode=True
sys.path[:0]=[__file__.rsplit('/',1)[0]]
from common import *
sc=subset(src='case',subset=True)
K={}
for k in (142,141):
 o=sc.objects[people[k]]
 o.modifiers[-1].show_viewport=False
 me=o.data
 for name in ('Gather','Palms '+str(k),'Expression '+str(k),'Atelier • cut','Atelier • weave','Atelier • movement'):
  v=np.empty((len(me.vertices),3),'f')
  me.attributes[name].data.foreach_get('vector',v.ravel())
  K[str(k)+name]=v
 for tag in ('Expression','Fitting at the clock'):
  g=o.modifiers[tag].node_group
  for c in g.animation_data.action.fcurves:
   lab=g.nodes[c.data_path.split('"')[1]].label
   print(g.name,lab,c.data_path)
   K[str(k)+lab]=np.array([c.evaluate(f) for f in np.arange(949.,1049.01,.25)])
for f in (951,961,970,980,995,1005,1020,1030,1046):
 dg=setframe(sc,f)
 for k in (141,142):
  o=sc.objects[people[k]]
  K[f'{k}p{f}']=coords(o.evaluated_get(dg),False)
np.savez(folder/'bind.npz',**K)
