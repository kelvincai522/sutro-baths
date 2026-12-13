import bpy,sys,numpy as np,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
s=bpy.context.scene
for m in bpy.data.materials:
 if m.name.startswith('07 · Palm | '):
  print(m.name)
  for n in m.node_tree.nodes:
   print(n.name,n.type,' '.join(p.name+'='+((p.links[0].from_node.name if p.is_linked else str(p.default_value) if hasattr(p,'default_value') else '')) for p in n.inputs if p.is_linked or p.name in ['Roughness','Scale','Detail','Specular IOR Level','Weight','Coat Weight','Subsurface Weight','Specular','Factor']))
  break
ss=json.load(open('geometry/close/silver.json'))
for k in (137,138,141,142):
 for o in [s.objects[ss[str(k)]['name']],s.objects['Atelier • millinery and hair '+str(k)]]:
  print(o.name,len(o.data.vertices),o.data.has_custom_normals,[m.name+':'+m.node_group.name for m in o.modifiers if m.type=='NODES'])
  print([m.material.name for m in o.material_slots])
  if o.name.startswith('Atelier'):
   print('attributes',list(o.data.attributes.keys()))
  else:
   for slot in o.material_slots:
    if slot.material and ('ear' in slot.material.name.lower() or 'wire' in slot.material.name.lower()):print(slot.material.name)
