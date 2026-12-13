"""Fine satins, hat bindings, jewellery, flowers and wire spectacles in the clock gallery."""
from bathfinish import *
@lru_cache(None)
def accessory(k):
 palettes={
  "umberhair":("Chestnut","#3c2115",.379,.042,.063),
  "browhair":("Walnut","#201711",.372,.051,.074),
  "sunhair":("Honey","#824522",.358,.039,.078),
  "warmhair":("Dark russet","#572a1c",.427,.065,.081),
  'linen':('Linen cuff','#e6dcc9',.574,.012,.024),
  'lining':('Sleeve lining','#8e8076',.52,.109,.024),
 'shade':('Fold underside','#150f12',.532,.04,.01),
 'edge':('Grosgrain edge','#403739',.342,.09,.13),
 'stud':('Collar studs','#efd695',.247,.73,.26),
 'patina':('Gold-filled wire','#eabd7a',.218,.915,.26),
 'steel':('German silver','#c5cbc8',.186,.92,.22),
 'bone':('Horn pads','#94644a',.502,.024,.062),
 'pearl':('River pearls','#efdec3',.255,.09,.31),
 'gold':('Earring wire','#e5ab4d',.192,.86,.27),
 'garnet':('Garnet','#74182b',.197,.24,.517),
 'lace':('Scallop stitch','#edddbe',.654,.033,.007),
 'braid':('Braided edge','#906641',.521,.036,.02),
 'sprig':('Fresh leaves','#294c30',.493,.01,.04),
 'poppy':('Carnation','#ae1426',.62,.02,.006),
 'poppy2':('Carnation • lip','#d43231',.515,.017,.007),
 'cream':('Gardenia','#f8ead3',.67,.00,.004),
 'cream2':('Gardenia • lip','#efd4af',.606,.00,.01),
 'port':('Port silk','#582531',.321,.05,.15),
 'silk':('Silk bow','#1e1b24',.306,.039,.11),
 'teal':('Cravat silk','#14292e',.318,.041,.13),
 'umber':('Bronze silk','#53311d',.384,.041,.13),
 'velvet':('Chocolate silk','#412324',.364,.051,.16)
 }
 if k=='lenses':
  m,t=mat('The optician • weak lens','#baeeee')
  fres=node(t,'ShaderNodeFresnel',-673,-110);connect(t,fres,'IOR',1.477)
  amp=calc(t,'MULTIPLY',fres,1.35,x=-387,y=-104)
  reflects=bsdf(t,(.86,.923,.96),.071,1.,x=-200,y=-293)
  tr=color_shader(t,'Transparent',(.976,.987,.978),-112,294)
  lp=node(t,'ShaderNodeLightPath',-825,530)
  p=calc(t,'SUBTRACT',1.,lp.outputs['Is Shadow Ray'],x=-561,y=521)
  fac=calc(t,'MULTIPLY',p,amp,x=-180,y=623)
  sh=mix(t,fac,tr,reflects,251,339)
  finish(t,sh)
  return m
 name,c,rough,mt,coat=palettes[k]
 m,t=mat('Balcony • '+name,c)
 b=bsdf(t,c,rough,mt,coat=coat)
 if k in ('silk','port','teal','umber','velvet','edge','shade'):
  connect(t,b,'Anisotropic',.352);connect(t,b,'Sheen Weight',.244);connect(t,b,'Sheen Roughness',.445)
 if k in ('poppy','cream','poppy2','cream2','lace','braid'):
  connect(t,b,'Sheen Weight',.167);connect(t,b,'Subsurface Weight',.101);connect(t,b,'Subsurface Scale',.0016)
 if k in ('pearl','garnet'):
  connect(t,b,'Subsurface Weight',.118);connect(t,b,'Subsurface Scale',.0017)
 finish(t,b);return m
def detail_times(ob,start=452,finish=1440):
 for f,hid in ((1,True),(start-1,True),(start,False),(finish,False)):
  for k in ['hide_render','hide_viewport']:
   setattr(ob,k,hid);ob.keyframe_insert(data_path=k,frame=f,group='After the plunge')
 ob.animation_data.action.name=ob.name+'   /   detail'
def adorn(sc):
 rec=json.loads((ROOT/'geometry'/'close'/'silver.json').read_text())
 objs=[]
 for k,d in rec.items():
  owner=bpy.data.objects.get(d['name'])
  assert owner and owner.type=='MESH',str(d)
  assert len(owner.data.vertices)==len(np.load(ROOT/'geometry'/'people'/(d['key']+'.npz'))['v']),(owner.name,d['key'])
  tailor(owner,d)
  portrait(owner,d)
  if d["key"].startswith("sf"):lace(owner,d)
  fabric={'129':'umber','131':'velvet','135':'port','136':'silk','139':'umber','142':'teal','144':'silk','146':'port'}.get(k,'silk')
  mm=[accessory(fabric if s=='silk' else s) for s in d['mats']]
  ob=linkup(owner,'North gallery • dress details '+k,d['file'],mm,range(len(mm)))
  ob['Detail']=(', '.join(d['mats']))
  ob.visible_shadow=True;ob.visible_diffuse=True
  detail_times(ob)
  assert len(ob.data.vertices)==d['verts']
  assert len(ob.data.polygons)==d['tris']
  objs.append(ob)
 sc.frame_set(1)
 bpy.context.view_layer.update()
 return objs

def appear(n,tag='Gallery'):
 for k,val in ((1,0.),(451,0.),(452,1.),(1440,1.)):
  n.outputs[0].default_value=val;n.outputs[0].keyframe_insert(data_path='default_value',frame=k,group=tag)

@lru_cache(None)
def sleeve(tag='Gather'):
 from splash import start_nodes,output
 t,g=start_nodes('Tailoring • upper gallery')
 input=g.node;input.location=(-957,311)
 v=node(t,'GeometryNodeInputNamedAttribute',-957,-19,data_type='FLOAT_VECTOR')
 connect(t,v,'Name',tag)
 q=node(t,'ShaderNodeValue',-950,-321)
 q.label='After the dive'
 appear(q)
 d=vec(t,'SCALE',v,q,-651,-45)
 m=node(t,'GeometryNodeSetPosition',-298,343)
 connect(t,m,'Geometry',g);connect(t,m,'Offset',d)
 output(t,m,51,352)
 t.animation_data.action.name='Tailoring • sleeves'
 return t

def tailor(owner,d):
 h=np.load(ROOT/'geometry'/'close'/(d['file']+'.npz'))['fit']
 if not len(h):return
 me=owner.data
 tag='Shoulder dart' if d['file']=='cuff621' else 'Gather'
 assert len(h)==len(me.vertices)
 if tag in me.attributes:
  a=me.attributes[tag]
  v=np.empty_like(h)
  a.data.foreach_get('vector',v.ravel())
  assert np.max(np.abs(h-v))<1.0e-6
 else:
  a=me.attributes.new(name=tag,type='FLOAT_VECTOR',domain='POINT')
  a.data.foreach_set('vector',h.ravel())
 mod=owner.modifiers.new('Tailoring','NODES');mod.node_group=sleeve(tag)
 if hasattr(owner.modifiers,'move'):owner.modifiers.move(len(owner.modifiers)-1,0)
 else:
  with bpy.context.temp_override(object=owner,active_object=owner):
   bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0)
 assert owner.modifiers[0]==mod
 me.update()

@lru_cache(None)
def piping():
 t=bpy.data.node_groups.new('Passementerie • cotton, velvet, gold thread','ShaderNodeTree')
 for k in ['Plain','Wool','Lawn','Satin']:t.interface.new_socket(name=k,in_out='INPUT',socket_type='NodeSocketColor')
 t.interface.new_socket(name='Panel',in_out='INPUT',socket_type='NodeSocketFloat')
 t.interface.new_socket(name='Lace',in_out='OUTPUT',socket_type='NodeSocketColor')
 p=node(t,'NodeGroupInput',-1153,192)
 out=node(t,'NodeGroupOutput',737,439)
 # These are the UVs of each dress at the cutting table in the rest pose.
 coord=node(t,'ShaderNodeTexCoord',-2884,576).outputs['UV']
 sep=node(t,'ShaderNodeSeparateXYZ',-2662,576);connect(t,sep,0,coord)
 x=calc(t,'ABSOLUTE',sep.outputs[0],x=-2461,y=551)
 z=sep.outputs[1]
 val=node(t,'ShaderNodeValue',-1660,1004);val.label='Dress detail'
 appear(val);t.animation_data.action.name='Tailoring • bodices'
 limit=calc(t,'GREATER_THAN',z,1.152,x=-2114,y=1091)
 span=calc(t,'LESS_THAN',x,.248,x=-2114,y=892)
 sh=calc(t,'MULTIPLY',limit,span,x=-1878,y=989)
 amount=calc(t,'MULTIPLY',sh,val,x=-734,y=1008)
 def stripe(q,y,c,width,left,bottom):
  a=calc(t,'SUBTRACT',q,y,x=left,y=bottom)
  b=calc(t,'ABSOLUTE',a,x=left+184,y=bottom)
  return calc(t,'LESS_THAN',b,width,x=left+368,y=bottom)
 yoke=calc(t,'MULTIPLY_ADD',x,-.538,z,x=-2243,y=582)
 edge=calc(t,'SUBTRACT',yoke,1.296,x=-2054,y=600)
 shoulder=calc(t,'MULTIPLY_ADD',x,-1.31,.241,x=-2054,y=342)
 y=calc(t,'MINIMUM',edge,shoulder,x=-1838,y=484)
 above=calc(t,'GREATER_THAN',y,0.,x=-1407,y=534)
 cond=calc(t,'MULTIPLY',above,p.outputs[4],x=-906,y=401)
 tex=node(t,'ShaderNodeTexCoord',-2041,-763).outputs['Generated']
 weave=noise(t,tex,154,2,.625,-1725,-726)
 rnd=calc(t,'MULTIPLY_ADD',weave,.762,.629,x=-1465,y=-782)
 # A continuous velvet border with looped gold thread and a raised pale picot.
 aw=calc(t,'MULTIPLY',x,321.,x=-2262,y=116)
 wk=calc(t,'COSINE',aw,x=-2061,y=114)
 scallop=calc(t,'MULTIPLY_ADD',wk,.00281,y,x=-1827,y=112)
 dy1=stripe(scallop,-.0215,None,.00489,-1515,4)
 dy2=stripe(scallop,-.0304,None,.00141,-1515,-207)
 dy3=stripe(scallop,.0,None,.0031,-1515,-414)
 col=rgb(t,'MIX',p.outputs[1],p.outputs[2],cond,-638,480)
 c1=rgb(t,'MIX',col,p.outputs[3],dy1,-429,406)
 c2=rgb(t,'MIX',c1,'#b79552',dy2,-233,363)
 c3=rgb(t,'MIX',c2,p.outputs[2],dy3,-14,332)
 c4=rgb(t,'MULTIPLY',c3,rnd,1.,196,336)
 connect(t,out,0,rgb(t,'MIX',p.outputs[0],c4,amount,478,489))
 return t
def lace(owner,d):
 g=np.load(ROOT/'geometry'/'people'/(d['key']+'.npz'))
 keys=list(map(str,g['materials']))
 assert owner.data.uv_layers.active
 colors=[tuple(owner.material_slots[keys.index(name)].material.diffuse_color[:3]) for name in ('cloth','shirt','ribbon')]
 for name in ('cloth','shirt','ribbon'):
  slot=owner.material_slots[keys.index(name)]
  assert slot.link=='OBJECT'
  m=slot.material.copy();m.name='North gallery • '+name+' '+d['key']
  t=m.node_tree
  b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
  sock=b.inputs['Base Color'].links[0].from_socket
  for q in t.nodes:
   if q.type in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL'):q.location.x+=429
  gp=node(t,'ShaderNodeGroup',-64,442,node_tree=piping())
  gp.width=287
  for j,c in enumerate([sock]+colors+[int(d['key'][-2:])%2]):connect(t,gp,j,c)
  connect(t,b,'Base Color',gp)
  slot.material=m
@lru_cache(None)
def facegrain():
 t=bpy.data.node_groups.new('Portrait • gallery light','ShaderNodeTree')
 for nm,typ in [('Colour','Color'),('Normal','Vector'),('Finish','Float')]:
  t.interface.new_socket(name=nm,in_out='INPUT',socket_type='NodeSocket'+typ)
  t.interface.new_socket(name=nm,in_out='OUTPUT',socket_type='NodeSocket'+typ)
 in0=node(t,'NodeGroupInput',-1060,757)
 out=node(t,'NodeGroupOutput',948,496)
 coord=node(t,'ShaderNodeTexCoord',-1768,40)
 v=vec(t,'MULTIPLY',coord.outputs['Generated'],(1.189,.569,1.78),-1543,-29)
 val=node(t,'ShaderNodeValue',-1454,1052)
 val.label='Fine grain'
 appear(val);t.animation_data.action.name='Close view • skin finish'
 a=noise(t,v,34.37,3.491,.687,-1307,281)
 b=noise(t,v,91.4,2.871,.586,-1307,-130)
 c=noise(t,v,531.74,3.274,.614,-1307,-533)
 color=ramp(t,a,[(.123,(.758,.594,.543)),(.476,(.962,.943,.955)),(.821,(1.091,1.113,1.08))],-946,178)
 blush=ramp(t,b,[(.23,(.769,.735,.671)),(.364,(.969,.95,.93)),(.69,(1.082,1.054,1.041))],-945,-216)
 skin=rgb(t,'MULTIPLY',in0.outputs[0],color,val,-382,644)
 skin=rgb(t,'MULTIPLY',skin,blush,val,-136,692)
 contrast=calc(t,'MULTIPLY_ADD',a,.352,-.216,x=-634,y=-453)
 lower=calc(t,'MULTIPLY_ADD',contrast,val,in0.outputs[2],x=137,y=-476)
 amount=calc(t,'MULTIPLY',val,.212,x=-417,y=-613)
 w=bump(t,b,.00065,amount,-105,-83,in0.outputs[1])
 n=bump(t,c,.00028,amount,251,-179,w)
 for j,q in enumerate((skin,n,lower)):connect(t,out,j,q)
 return t
def portrait(owner,d):
 names=list(map(str,np.load(ROOT/'geometry'/'people'/(d['key']+'.npz'))['materials']))
 slot=owner.material_slots[names.index('skin')];assert slot.link=='OBJECT'
 m=slot.material.copy();m.name='Portrait • '+d['key']
 t=m.node_tree
 b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
 for n in t.nodes:
  if n.type in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL'):n.location.x+=445
 p=node(t,'ShaderNodeGroup',-13,468,node_tree=facegrain());p.width=278
 for j,nm in enumerate(('Base Color','Normal','Roughness')):
  v=b.inputs[nm].links[0].from_socket
  connect(t,p,j,v);connect(t,b,nm,p.outputs[j])
 slot.material=m
