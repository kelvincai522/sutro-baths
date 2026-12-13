import sys,bpy,os,json
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from variety import named,members
f={**named,**members};f={int(k):v['name'] for k,v in f.items()}
f[444]='On the high board  ·  444'
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(root/'scene'/'SURF.blend'),link=False) as (main,sub):
 sub.objects=[f[k] for k in (444,556,557,558,559,560,581,582,583,584)]
for o in sub.objects:
 print('ROLE',o.name,len(o.data.vertices),o.data.name,o.data.users,flush=True)
 print('A',[z.name for z in o.data.attributes])
 print('D',[(p.name,p.type) for p in o.modifiers])
 print('M',[(k,s.material.name,s.link,s.material.users) for k,s in enumerate(o.material_slots) if s.material])
 if o.name in [f[444],f[556]]:
  for i in [0,5,6]:
   mat=o.material_slots[i].material;t=mat.node_tree
   print('MAT',i,mat.name)
   for n in t.nodes:
    if n.type in ('GROUP','ATTRIBUTE','MIX_SHADER','BSDF_PRINCIPLED','OUTPUT_MATERIAL'):
     print('NODE',n.name,n.type,tuple(n.location),getattr(n,'attribute_name',''),str(n.node_tree.name) if n.type=='GROUP' else '',[str(a.from_node.name)+'.'+a.from_socket.name+'->'+a.to_socket.name for a in t.links if a.to_node==n])
