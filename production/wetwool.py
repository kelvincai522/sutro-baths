"""Damp wool, embroidery, crease patterns and articulated details for the northern tank walk."""
from outfitting import *
from neardeck import passes,standing,swimming,riding
from variety import first,lineup,later
from tideworks import switch
from handles import morph
from anatomy import parameters
pigments.update({
 'bm01':('#271c1d','#342220','#6f4830','#946441'),
 'bm05':('#161516','#342120','#3f2a20','#563621'),
 'bm08':('#181516','#2e1e1e','#412721','#70422c'),
 'bm10':('#141113','#20181b','#322420','#583b25')})

from splash import start_nodes,output

pigments.update({
 'bm00':('#201618','#301b1c','#402521','#654633'),
 'bm03':('#25171a','#392421','#603e23','#986644'),
 'bm06':('#161315','#1e1619','#37221c','#4b3323'),
 'bm09':('#181116','#281818','#40291f','#58412d'),
 'bm11':('#231919','#3a231d','#67422e','#906545'),
 'bf04':('#21171a','#321d1a','#4e3626','#693929'),
 'bf06':('#16141a','#1a1616','#291f1c','#37291e'),
 'bf08':('#241516','#312220','#533420','#6e4b36'),
 'bf11':('#141020','#221a1f','#342524','#533920')
})
def keyed(n,before=False):
 for f,v in [(1,0.),(439 if before else 590,0.),(493 if before else 627,1.),(1441,1.)]:
  n.outputs[0].default_value=v
  n.outputs[0].keyframe_insert(data_path='default_value',frame=f,group='After the swim')
 n.label='In focus beyond the waterline'
 return n.outputs[0]
TONE='Anatomical colour'
FOLDS='Damp folds'
BRAID='Distance to braid'
def fill(obj,k,val):
 me=obj.data
 tag='vector' if val.ndim==2 else 'value'
 h=np.ascontiguousarray(val,dtype='f')
 assert len(h)==len(me.vertices)
 if k in me.attributes:
  a=me.attributes[k]
  v=np.empty_like(h)
  a.data.foreach_get(tag,v.ravel())
  assert np.max(np.abs(h-v))<1.0e-6
 else:
  a=me.attributes.new(name=k,type='FLOAT_VECTOR' if h.ndim==2 else 'FLOAT',domain='POINT')
  a.data.foreach_set(tag,h.ravel())
  me.update()
def pattern(obj,k,garment):
 tag='Pattern '+str(k)
 early=k in first
 a=439 if early else 589
 b=497 if early else 631
 v=np.load(NEAR/('person%d.npz'%k))['trim' if garment else 'shape']
 g=morph(obj,v,'Detail fit • '+str(k) if garment else 'Body and cloth • '+str(k),tag,[(1,0.),(a,0.),(b,1.),(1440,1.)])
 return g
def prepare(obj,d,k):
 pattern(obj,k,False)
 pigment=np.load(NEAR/(d['key']+'-map.npz'))
 fill(obj,'Gloss mask',pigment['phys'])
 with np.load(NEAR/(d['file']+'_color.npz')) as q:
  fill(obj,TONE,q['color']*pigment['color']);fill(obj,BRAID,q['braid'])
def complexion(obj,role,slot,active,strength,exposed):
 q=obj.material_slots[slot]
 assert q.link=='OBJECT'
 old=q.material
 body=tidecoat(obj,strength,(.864,.875,.881) if exposed else (.929,.877,.833),.238,.838,slot=slot)
 body.name=role+' • close view'
 t=body.node_tree
 b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
 u=next(n for n in t.nodes if n.type=='GROUP' and n.node_tree.name.startswith('Sea light'))
 orig=u.inputs[0].links[0].from_socket
 v=node(t,'ShaderNodeAttribute',349,995,attribute_name=TONE)
 col=rgb(t,'MULTIPLY',orig,v.outputs['Vector'],.962,589,905)
 connect(t,u,0,col)
 r=b.inputs['Roughness'].links[0].from_socket
 if exposed:
  connect(t,b,'Roughness',calc(t,'ADD',r,.031,x=386,y=-650))
  connect(t,b,'Specular IOR Level',.343)
 connect(t,b,'Coat Roughness',.168 if exposed else .129)
 connect(t,b,'Subsurface Weight',.167)
 from sunwash import portrait
 connect(t,u,0,portrait(t,b,col,exposed))
 resolve_material(old,body);near(obj,role,body,active)
def wool(obj,role,slots,braids,k):
 q=obj.material_slots[slots.index('cloth')]
 assert q.link=='OBJECT'
 m=q.material.copy();m.name=role+' • fine jersey'
 t=m.node_tree
 b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
 u=next(n for n in t.nodes if n.type=='GROUP' and n.node_tree.name.startswith('Sea light'))
 orig=u.inputs[0].links[0].from_socket
 for n in t.nodes:
  if n.type in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL') or n==u:n.location.x+=1276
 amount=keyed(node(t,'ShaderNodeValue',127,401),k in first)
 v=node(t,'ShaderNodeTexCoord',-1227,-718).outputs['Generated']
 g=vec(t,'MULTIPLY',v,(1.13,.519,1.707),-974,-835)
 stains=noise(t,g,10.18,4.3,.65,-740,-819)
 fluff=noise(t,g,390.,2.,.614,-740,-1241)
 damp=ramp(t,stains,[(.24,(.554,.515,.463)),(.419,(.804,.81,.837)),(.534,(1.013,1.041,1.031)),(.761,(1.224,1.241,1.289))],-437,-738,'B_SPLINE')
 tone=rgb(t,'MULTIPLY',orig,damp,.581,259,934)
 if braids and 'piping' in slots:
  edge=tuple(obj.material_slots[slots.index('piping')].material.diffuse_color[:3])
  distance=node(t,'ShaderNodeAttribute',-791,1416,attribute_name=BRAID).outputs['Fac']
  d=calc(t,'ABSOLUTE',calc(t,'SUBTRACT',distance,.0109,x=-537,y=1417),x=-316,y=1417)
  a=calc(t,'MULTIPLY_ADD',d,-617.,2.257,x=-89,y=1405)
  a.node.use_clamp=True
  tone=rgb(t,'MIX',tone,scale(edge,.791),a,511,1063)
 mix=rgb(t,'MIX',orig,tone,amount,824,715)
 connect(t,u,0,mix)
 old=b.inputs['Roughness'].links[0].from_socket
 delta=calc(t,'MULTIPLY_ADD',stains,.232,-.021,x=-24,y=-425)
 rough=calc(t,'MULTIPLY_ADD',delta,amount,old,x=409,y=-425)
 connect(t,b,'Roughness',rough)
 n0=b.inputs['Normal'].links[0].from_socket
 n=bump(t,fluff,.00061,calc(t,'MULTIPLY',amount,.251,x=415,y=-849),710,-899,n0)
 connect(t,b,'Normal',n)
 connect(t,b,'Sheen Weight',calc(t,'MULTIPLY_ADD',amount,.029,b.inputs['Sheen Weight'].default_value,x=921,y=-230))
 t.animation_data.action.name=role+' • jersey'
 q.material=m
def apply(sc):
 rec={**json.loads((NEAR/'extras.json').read_text()),**json.loads((NEAR/'sundry.json').read_text())}
 added=[]
 for k,active in {**passes,**lineup}.items():
  desc=rec[str(k)]
  obj=bpy.data.objects[desc['name']];key=desc['key']
  with np.load(ROOT/'geometry'/'people'/(key+'.npz')) as a:slots=list(a['materials'])
  role=('Sea bathing • '+str(k))
  print('Bather',k,key,obj.name,flush=True)
  prepare(obj,desc,k)
  exposed=(k in standing or (k in lineup and k!=443))
  complexion(obj,role,slots.index('skin'),active,.219 if exposed else .311,exposed)
  wool(obj,role,slots,key.startswith('bm'),k)
  mats=[dressing(key,s) for s in desc['mats']]
  ob=linkup(obj,role,desc['file'],mats,range(len(mats)))
  assert len(ob.data.vertices)==desc['verts']
  pattern(ob,k,True)
  ob['Detail']='Lashes, eyebrows, hair and droplets'+('. Parted moustache.' if k in (536,547,555,558,582) else '')
  if k in (536,547,555,556,557,558,559,560,582):ob.visible_shadow=True
  switch(ob,active[0],active[3] if active[3]<1420 else 1443)
  added.append(ob)
 sc.frame_set(1);bpy.context.view_layer.update()
 return added

def posture():
 from neardeck import named
 from performance import reduce_keys
 names0={556:named[556]['name'],557:named[557]['name'],79:'Bather   79',83:'Bather   83',444:'On the high board  ·  444',449:named[449]['name'],450:named[450]['name']}
 for k in names0:
  rig=bpy.data.objects[names0[k]].parent
  action=rig.animation_data.action
  with np.load(NEAR/('joint%d.npz'%k)) as q:
   fr=q['fr'];names=q['names'];R=np.stack([np.array(rig.data.bones[n].matrix_local.to_3x3()) for n in names])
   data=[]
   for field in ('local','ref'):
    d=q[field].copy()
    d[:,:,1:]=np.einsum('njk,jkl->njl',d[:,:,1:],R)
    data.append(d)
  cn=0
  for i,name in enumerate(names):
   path='pose.bones["'+str(name)+'"].rotation_quaternion'
   orig=data[1][:,i];new=data[0][:,i]
   matching=[fc for fc in action.fcurves if fc.data_path==path]
   pb=rig.pose.bones[name]
   ids=np.array([1,501,570,589,600,745,803,833,846,1065,1372,1427])
   samples=[fc.evaluate(f) for f in ids for fc in matching]
   prior=np.stack([np.interp(ids,fr,z) for z in orig.T],1)
   if matching:
    assert len(matching)==4
    assert np.max(abs(prior-np.reshape(samples,(-1,4))))<.000062,(k,name)
   else:assert np.max(abs(prior-np.array(pb.rotation_quaternion)))<.000062
   if np.max(abs(new-orig))<1e-6:continue
   for fc in matching:action.fcurves.remove(fc)
   ix=reduce_keys(fr,new,.000004)
   animate(rig,path,fr[ix],new[ix])
   cn+=1
  print('Choreography',k,cn,'bones updated',flush=True)
  rig['Detail']={556:'Raising a hand to shade his eyes',557:'Shifting his weight, resting one hand on the other',444:'Reaching out before the swan dive'}.get(k,'Reaching for balance, heel lift at the slide exit')
