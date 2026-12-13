from pathlib import Path
x=Path("dawnprobe.py").read_text()
x=x[:x.index("print('Jumps'")]+'''
import inlet.palette as cotton
t=cotton.apply(sc)
for k,n in jersey.people().items():
 o=sc.objects[n]
 for sl in o.material_slots:
  m=sl.material
  if not m or not m.use_nodes or ('jersey' not in m.name and 'Wool' not in m.name):continue
  tc=m.node_tree;ad=tc.animation_data
  print(k,m.name,m.users,sl.link,ad and ad.action and ad.action.users,[(n.name,round(n.inputs['Distance'].default_value,6),n.label) for n in tc.nodes if n.type=='BUMP'],[n.label for n in tc.nodes if n.type=='VALUE'],flush=True)
'''
Path('fabricprobe.py').write_text(x)
