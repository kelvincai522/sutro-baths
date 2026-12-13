"""Keep fibres in the garment's rest frame. Break the highlights where a surface has dried."""
from finishes import *
@lru_cache(None)
def textile(kind):
 wet=kind in ['bathing','skin','jersey']
 flesh=kind in ['skin','face']
 logo=kind=='jersey'
 t=bpy.data.node_groups.new({
  'skin':'Water droplets on exposed skin','face':'Face and hands • dry','bathing':'Rental jersey wool • damp folds',
  'dry':'Worsted wool • nap and pressed creases','jersey':'Damp flocked lettering'
 }[kind],'ShaderNodeTree')
 t.interface.new_socket(name='Base',in_out='INPUT',socket_type='NodeSocketColor')
 for name,typ in [('Tint','Color'),('Roughness','Float'),('Normal','Vector'),('Damp sheen','Float')]:
  t.interface.new_socket(name=name,in_out='OUTPUT',socket_type='NodeSocket'+typ)
 pin=node(t,'NodeGroupInput',-1924,1198)
 out=node(t,'NodeGroupOutput',941,528)
 tc=node(t,'ShaderNodeTexCoord',-2364,337).outputs['Generated']
 p=vec(t,'MULTIPLY',tc,(1.076,.435,1.82),-2111,347)
 # Use a pigment field with independent high-frequency specular breakup.
 s=vec(t,'MULTIPLY',p,(1.16,1.14,.598 if wet else 1.38),-1846,312)
 f=noise(t,s,22.73 if flesh else 9.836,3.69,.61,-1631,357)
 fleck=noise(t,p,183.21,2,.57,-1578,-548)
 pigment=pin.outputs[0]
 if wet:
  # Only the near-surface region stays uniformly wet. On the decks the gloss breaks into patches.
  xyz=node(t,'ShaderNodeNewGeometry',-2161,1106)
  z=node(t,'ShaderNodeSeparateXYZ',-1918,925);connect(t,z,0,xyz.outputs[0])
  dry=calc(t,'MULTIPLY_ADD',z.outputs[2],-.735,1.091,x=-1581,y=795)
  dry.node.use_clamp=True
  h=calc(t,'MULTIPLY_ADD',f,3.57,-1.36,x=-1291,y=794)
  h.node.use_clamp=True
  damp=calc(t,'MAXIMUM',h,dry,x=-936,y=915)
  coef=calc(t,'MULTIPLY_ADD',damp,-.106 if flesh else -.203,1.046 if flesh else 1.072,x=-716,y=969)
  pigment=rgb(t,'MULTIPLY',pin.outputs[0],coef,1,-373,1150)
 tint=ramp(t,f,[(.2,(.83,.791,.756) if flesh else .701),(.531,(1.007,1.,.99) if flesh else 1.),(.837,(1.13,1.15,1.19) if flesh else 1.27)],-1244,491)
 colour=rgb(t,'MULTIPLY',pigment,tint,.595 if flesh else .688,313,796)
 if flesh:
  # Pores and fine droplets on the forehead and shoulders.
  base=bump(t,fleck,.00067,.284,-956,-441)
  main=calc(t,'MULTIPLY_ADD',fleck,.189,.339 if wet else .371,x=-902,y=525)
  if wet:
   d=node(t,'ShaderNodeTexVoronoi',-1234,-73,voronoi_dimensions='3D')
   connect(t,d,'Vector',p);connect(t,d,'Scale',102.31)
   distance=d.outputs['Distance']
   drops=ramp(t,distance,[(.0,1.),(.061,.948),(.112,.747),(.157,.315),(.18,0),(.233,0)],-928,-69)
   droplet=calc(t,'MULTIPLY',damp,drops,x=-545,y=-122)
   main=calc(t,'MULTIPLY_ADD',damp,-.097,main,x=-348,y=532)
   rough=calc(t,'MULTIPLY_ADD',droplet,-.202,main,x=179,y=510)
   rough.node.use_clamp=True
   normal=bump(t,droplet,.00193,.593,-97,-185,base)
   coat=calc(t,'MULTIPLY_ADD',droplet,.385,.039,x=311,y=-157)
  else:rough=main;normal=base;coat=.018
 else:
  # Low, directional compression creases end in a short nap.
  offset=vec(t,'SCALE',f.outputs['Color'],.0636,-1236,51)
  v=vec(t,'ADD',p,offset,-965,128)
  v=vec(t,'MULTIPLY',v,(.743,1.08,3.82),-731,129)
  crease=noise(t,v,10.166,1.76,.431,-533,103)
  ridge=ramp(t,crease,[(.173,.164),(.342,.33),(.45,.705),(.605,.817),(.886,.184)],-297,13)
  nap=bump(t,fleck,.00061,.271,-711,-367)
  normal=bump(t,ridge,.00347 if wet else .0045,.53,49,-91,nap)
  variation=calc(t,'MULTIPLY_ADD',f,.244,.452 if wet else .51,x=-413,y=531)
  if wet:
   rough=calc(t,'MULTIPLY_ADD',damp,-.127,variation,x=51,y=527)
   coat=calc(t,'MULTIPLY_ADD',damp,.037,.007,x=311,y=27)
  else:rough=variation;coat=.005
 for index,value in enumerate((colour,rough,normal,coat)):connect(t,out,index,value)
 return t
def apply_fibres():
 n=0
 for m in bpy.data.materials:
  if not m.use_nodes:continue
  if m.name.startswith('Wool • '):kind='bathing' if 'wet' in m.name else 'dry'
  elif m.name.startswith('Patrons • '):kind='skin' if 'wet' in m.name else 'face'
  elif m.name.startswith('Rental jersey • '):kind='jersey'
  else:continue
  t=m.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
  c=p.inputs['Base Color'].links[0].from_socket
  node1=node(t,'ShaderNodeGroup',-187,898,node_tree=textile(kind));node1.label=textile(kind).name
  if c.node.type=='GROUP':
   water=c.node
   before=water.inputs[0].links[0].from_socket
   connect(t,node1,0,before)
   connect(t,water,0,node1.outputs[0])
  else:connect(t,node1,0,c);connect(t,p,'Base Color',node1.outputs[0])
  for idx,field in enumerate(['Roughness','Normal','Coat Weight']):connect(t,p,field,node1.outputs[idx+1])
  if kind in ['face','skin']:
   p.inputs['Subsurface Weight'].default_value=.153 if kind=='face' else .156
   p.inputs['Subsurface Scale'].default_value=.0058
   p.inputs['Specular IOR Level'].default_value=.368
   p.inputs['Coat Roughness'].default_value=.157
   p.inputs['Coat IOR'].default_value=1.346
  else:
   p.inputs['Specular IOR Level'].default_value=.295 if kind=='dry' else .286
   p.inputs['Coat Roughness'].default_value=.257
   p.inputs['Coat IOR'].default_value=1.355
   p.inputs['Sheen Weight'].default_value=.11 if kind=='dry' else .061
  # Retain the base pigment weave and water-light nodes. Remove obsolete sockets and nodes.
  out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
  live=set()
  def visit(n):
   if n in live:return
   live.add(n)
   for s in n.inputs:
    for ln in s.links:visit(ln.from_node)
  visit(out)
  for k in list(t.nodes):
   if k not in live:t.nodes.remove(k)
  m.cycles.emission_sampling='NONE'
  m.update_tag()
  n+=1
 print('Refining %d costumes and skin materials'%n,flush=True)
