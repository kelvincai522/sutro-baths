"""The two deck passes. Six extra performers seen from the moving camera."""
from wardrobe2 import *
from cabinet import WINDOWS,NEAR
from clockstyle import tailor,appear,detail_times,accessory
pigments={
 'bm07':('#0f0b0e','#171115','#241812','#32211a'),
 'bm04':('#181012','#221717','#37231c','#482920'),
 'bm02':('#261818','#36231b','#5c3923','#7c5337'),
 'bf00':('#251615','#36231f','#5a392a','#784627'),
 'bf03':('#251916','#2e1d18','#3c251e','#644231')}
@lru_cache(None)
def dressing(key,kind):
 if kind.startswith('locks'):
  j=int(kind[-1]);color=pigments[key][j]
  m,t=mat('Bathing • '+key+' · '+kind,color)
  p=bsdf(t,color,.371-.028*j,coat=.056+.014*j,spec=.437)
  connect(t,p,'Coat Roughness',.199)
  connect(t,p,'Anisotropic',.281)
  finish(t,p);return m
 if kind=='liquid':return droplets(.25)
 if kind in ['oilcloth','creamseam','indigo','bandwhite']:
  color={'oilcloth':'#e5d6bc','creamseam':'#ceb895','indigo':'#202f43','bandwhite':'#fff1d7'}[kind]
  m,t=mat('Bathing cap • '+kind,color)
  uv=node(t,'ShaderNodeTexCoord',-1194,-139).outputs['Generated']
  detail=noise(t,uv,161.437,2.,.564,-911,-304)
  n=bump(t,detail,.00064,.174,-411,-185)
  c=ramp(t,detail,[(.19,scale(color,.796)),(.534,color),(.78,scale(color,1.174))],-411,245)
  p=bsdf(t,c,.489 if kind=='oilcloth' else .371,normal=n,coat=.173 if kind=='oilcloth' else .08)
  connect(t,p,'Coat Roughness',.245)
  connect(t,p,'Sheen Weight',.078)
  finish(t,p)
  return m
 return accessory(kind)
def twinstripe(ob,rec,slots):
 if 'piping' not in slots:return
 k='Parallel braid'
 me=ob.data
 if not k in me.attributes:
  v=np.load(NEAR/(rec['file']+'.npy'))
  a=me.attributes.new(name=k,type='FLOAT',domain='POINT')
  a.data.foreach_set('value',v)
  me.update()
 q=ob.material_slots[slots.index('cloth')]
 assert q.link=='OBJECT'
 shade=q.material.copy()
 shade.name='Bathing • braid '+rec['key']
 base=tuple(ob.material_slots[slots.index('piping')].material.diffuse_color[:3])
 t=shade.node_tree
 b=next(n for n in t.nodes if n.type=='GROUP' and n.node_tree.name.startswith('Sea light'))
 orig=b.inputs[0].links[0].from_socket
 for n in t.nodes:
  if n.type in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL','GROUP'):n.location.x+=934
 dist=node(t,'ShaderNodeAttribute',-944,943,attribute_name=k)
 a=calc(t,'GREATER_THAN',dist.outputs['Fac'],.0052,x=-616,y=1115)
 b1=calc(t,'LESS_THAN',dist.outputs['Fac'],.0099,x=-618,y=891)
 mask=calc(t,'MULTIPLY',a,b1,x=-332,y=992)
 timing=node(t,'ShaderNodeValue',-312,732);timing.label='After the dip'
 appear(timing)
 fac=calc(t,'MULTIPLY',mask,timing,x=-32,y=939)
 col=rgb(t,'MIX',orig,scale(base,.829),fac,254,677)
 connect(t,b,0,col)
 shade.node_tree.animation_data.action.name='Bathing • braid '+rec['key']
 q.material=shade

def put_on(sc):
 rec=json.loads((NEAR/'ribbon.json').read_text())
 objs=[]
 for seed,active in WINDOWS.items():
  desc=rec[str(seed)]
  name=desc['name'];key=desc['key']
  f,g,h,i=active
  actor=bpy.data.objects[name]
  info=np.load(ROOT/'geometry'/'people'/(key+'.npz'))
  assert len(actor.data.vertices)==len(info['v'])
  slots=list(info['materials'])
  tailor(actor,desc)
  twinstripe(actor,desc,slots)
  slot=slots.index('skin')
  old=actor.material_slots[slot].material
  gloss=.263 if seed!=623 else .309
  body=tidecoat(actor,gloss,(.958,.927,.917),.192,.67,slot=slot)
  role=('Bathers at the rail • '+str(seed))
  body.name=role+' • close view'
  resolve_material(old,body);near(actor,role,body,active)
  mats=[dressing(key,k) for k in desc['mats']]
  ob=linkup(actor,role,desc['file'],mats,range(len(mats)))
  assert len(ob.data.vertices)==desc['verts']
  ob['Detail']='Hair, brows, lashes and water droplets'
  if seed==622:
   ob['Detail']='Gathered bathing cap with draw tapes. Lashes, brows, wet hair and drops.'
   ob.visible_shadow=True
   ob.visible_diffuse=True
   detail_times(ob,start=452)
  else:
   for frame,hid in ((1,True),(f-1,True),(f,False),(i,False),(i+1,True)):
    for attr in ('hide_render','hide_viewport'):
     setattr(ob,attr,hid)
     ob.keyframe_insert(data_path=attr,frame=frame,group='On the narrow walks')
   ob.animation_data.action.name=role+' • fine detail'
  objs.append(ob)
 sc.frame_set(1);bpy.context.view_layer.update()
 return objs
