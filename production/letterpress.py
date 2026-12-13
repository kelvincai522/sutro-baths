"""Dye the existing wool program, keeping the same microstructure and underwater caustics."""
from finishes import *
def letter(m,i):
 new=m.copy()
 new.name='Baths • stamped '+m.name
 t=new.node_tree
 v=next(i for i in t.nodes if i.type=='GROUP' and i.node_tree.name.startswith('Sea light'))
 cloth=v.inputs[0].links[0].from_socket
 x,y=v.location
 for n in t.nodes:
  if n in [v] or n.type in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL'):n.location.x+=712.
 p=node(t,'ShaderNodeTexImage',x-59,y+724,image=i,extension='CLIP')
 p.label='White lettering'
 flaw=node(t,'ShaderNodeObjectInfo',x-464,y+1061)
 ink=calc(t,'MULTIPLY_ADD',flaw.outputs['Random'],.395,.548,x=x-220,y=y+1090)
 nap=next(n for n in t.nodes if n.type=='TEX_NOISE')
 curl=calc(t,'MULTIPLY_ADD',nap.outputs['Fac'],.349,.814,x=x-202,y=y+798)
 dye=calc(t,'MULTIPLY',ink,curl,x=x+27,y=y+1032)
 weight=calc(t,'MULTIPLY',p,dye,x=x+273,y=y+593)
 printcolor=rgb(t,'MIX',cloth,'#e8e0cc',weight,x=x+457,y=y+103)
 connect(t,v,0,printcolor)
 if t.animation_data and t.animation_data.action:t.animation_data.action.name=new.name
 return new
def apply(sc):
 cache={};count=0
 for o in sc.objects:
  if o.type!='MESH' or len(o.material_slots)<8:continue
  for j,s in enumerate(o.material_slots):
   if not s.material or not s.material.name.startswith('Rental jersey'):continue
   assert s.link=='OBJECT'
   i=next(x for x in s.material.node_tree.nodes if x.type=='TEX_IMAGE').image
   m=o.material_slots[j-1].material
   assert m.name.startswith(('Wool','Bathing')) or 'jersey' in m.name.lower(),(o.name,j,m.name)
   if (i,m) not in cache:cache[i,m]=letter(m,i)
   s.material=cache[i,m];count+=1
 print('Printed',count,'swimming costumes',len(cache),'cloth types',flush=True)
 return count
