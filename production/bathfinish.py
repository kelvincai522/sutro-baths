"""Close focus insert. Make a separate material instance for the overarm swimmer."""
from finishes import *
import json
def droplets(soft=.26):
 m,t=mat('Salt water • rounded beads','#effaff')
 p=bsdf(t,(.948,.985,1.),.043,spec=.497)
 connect(t,p,'Transmission Weight',.987)
 connect(t,p,'IOR',1.335)
 clear=color_shader(t,'Transparent',(.982,.997,1.),100,-84)
 lp=node(t,'ShaderNodeLightPath',-641,-93)
 skip=calc(t,'MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray'],x=-355,y=131)
 amt=calc(t,'MAXIMUM',skip,soft,x=-137,y=137)
 use=mix(t,amt,p,clear,474,22)
 finish(t,use)
 return m
def fibres(key='black'):
 mats=[]
 for j,col in enumerate(['#171416','#231815','#35241d','#563829']):
  m,t=mat('Slicked back • strand %d'%j,col)
  b=bsdf(t,col,.322-.019*j,coat=.078+.013*j,spec=.411)
  connect(t,b,'Coat Roughness',.186)
  connect(t,b,'Anisotropic',.278)
  finish(t,b)
  mats.append(m)
 return mats
def linkup(owner,tag,meshname,mats,mask=(0,1,2,3,4)):
 a=np.load(ROOT/'geometry'/'close'/(meshname+'.npz'))
 wt=a['w'];faces=a['f'];mi=a['mi']
 keep=np.isin(mi,mask)
 if not keep.all():
  faces=faces[keep];mi=mi[keep]
  sel,faces=np.unique(faces,return_inverse=True)
  verts=a['v'][sel];wt=wt[sel];faces=faces.reshape(-1,3)
 else:verts=a['v']
 rig=owner.parent
 ob=fastmesh(tag,verts,faces,mi,True,None,mats,owner.users_collection[0])
 for j,lab in enumerate(list(map(str,a['bones']))):
  group=ob.vertex_groups.new(name=lab)
  weights=wt[:,j]
  idx=np.nonzero(weights)[0]
  if not len(idx):continue
  q=idx[np.argsort(weights[idx])]
  vals,cuts=np.unique(weights[q],return_index=True)
  for val,p in zip(vals,np.split(q,cuts[1:])):
   if val:group.add(p.tolist(),float(val)/255,'REPLACE')
 o=ob.modifiers.new('Skin binding','ARMATURE')
 o.object=rig;o.use_deform_preserve_volume=True
 ob.parent=rig
 ob.cycles.use_deform_motion=True
 ob.visible_shadow=False
 ob.visible_diffuse=False
 ob.visible_volume_scatter=False
 ob.visible_glossy=True
 ob.visible_transmission=True
 ob['Source']=owner.name
 return ob
def tidecoat(owner,density=.345,tone=(.927,.884,.844),relief=.201,fade=1.,slot=0):
 base=owner.material_slots[slot].material
 assert 'Patrons' in base.name
 m=base.copy();m.name='Close view • wet skin'
 i=m.node_tree
 b=next(t for t in i.nodes if t.type=='BSDF_PRINCIPLED')
 under=next(t for t in i.nodes if t.type=='GROUP' and t.node_tree.name.startswith('Sea light'))
 orig=under.inputs[0].links[0].from_socket
 old=b.inputs['Normal'].links[0].from_socket
 for n in i.nodes:
  if n.type in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL','GROUP'):n.location.x+=900
 coords=node(i,'ShaderNodeTexCoord',-1195,-564)
 v=vec(i,'MULTIPLY',coords.outputs['Generated'],(1.075,.447,1.696),-926,-571)
 broad=noise(i,v,26.,3.,.562,-685,-534)
 cells=noise(i,v,149.,2.,.452,-682,-949)
 fine=noise(i,v,678.,2.,.584,-672,-1349)
 tone0=ramp(i,broad,[(.211,(1.021,.741,.701)),(.461,(.989,.961,.935)),(.755,(1.089,1.118,1.059))],-250,-573,'B_SPLINE')
 pigment=rgb(i,'MULTIPLY',orig,tone0,.83,-144,743)
 skin=rgb(i,'MULTIPLY',pigment,tone,1.,91,741)
 marks=ramp(i,cells,[(.197,(.768,.642,.537)),(.38,(.918,.87,.833)),(.531,(1.044,1.003,1.)),(.695,(1.069,1.098,1.057))],-290,-930,'EASE')
 skin=rgb(i,'MULTIPLY',skin,marks,fade*.755,307,711)
 connect(i,under,0,skin)
 coat=calc(i,'MULTIPLY_ADD',broad,1.2*density,.429*density,x=132,y=-561)
 r=calc(i,'MULTIPLY_ADD',cells,.456,.115,x=146,y=-827)
 nr=bump(i,cells,.00092,relief,153,-1087,old)
 pores=bump(i,fine,.000263,.227,501,-1205,nr)
 layer=bump(i,broad,.00088,.163,568,-840,nr)
 connect(i,b,'Subsurface Weight',.16)
 connect(i,b,'Subsurface Scale',.00314)
 connect(i,b,'Coat Weight',coat)
 connect(i,b,'Coat IOR',1.337)
 connect(i,b,'Coat Roughness',.124)
 connect(i,b,'Roughness',r)
 connect(i,b,'Normal',pores)
 connect(i,b,'Coat Normal',layer)
 owner.material_slots[slot].material=m
 return m
def choose():
 obj=bpy.data.objects.get('overarm  ·  242')
 assert obj and obj.type=='MESH' and len(obj.data.vertices)==19417
 return obj
def improve(phase='A'):
 ob=choose()
 details=[]
 if phase=='original':return []
 if phase in ('A','skin'):tidecoat(ob)
 if phase in ('B',):tidecoat(ob,.469,(.824,.784,.704),.281)
 if phase in ('C','D','E'):tidecoat(ob,.296,(.909,.886,.855),.188,fade=.634)
 if phase!='skin':
  detail=linkup(ob,'Overarm • hair and beads','sweep' if phase in ('C','D','E') else 'arms',fibres()+[droplets(.248 if phase=='A' else .164)])
  details.append(detail)
 return details
def pullfocus(sc):
 # Modify the keyed rotation and focal distance only within the follow.
 import math
 from mathutils import Matrix
 from math import radians
 values=np.load(ROOT/'geometry'/'sub8.npy')
 def rot(a,axis):return Matrix.Rotation(a,3,axis)
 qr=[tuple((rot(-radians(y),'Z')@rot(radians(90.+p),'X')@rot(radians(r),'Z')).to_quaternion()) for y,p,r in values[:,3:6]]
 for j in range(1,len(qr)):
  if np.dot(qr[j],qr[j-1])<0:qr[j]=tuple(-x for x in qr[j])
 rotq=np.array(qr)
 changed=0
 originals=np.load(ROOT/'geometry'/'sub7.npy')
 mask=np.max(np.abs(originals-values),axis=1)>1e-7
 for owner in [sc.camera,sc.camera.data]:
  act=owner.animation_data.action
  for curve in act.fcurves:
   if curve.data_path not in ['rotation_quaternion','dof.focus_distance']:continue
   data=rotq[:,curve.array_index] if curve.data_path=='rotation_quaternion' else values[:,7]
   assert len(curve.keyframe_points)==len(values)
   old=np.empty((len(values),2),dtype='f')
   curve.keyframe_points.foreach_get('co',old.ravel())
   assert np.max(np.abs(old[~mask,1]-data[~mask]))<.00007
   old[mask,1]=data[mask]
   curve.keyframe_points.foreach_set('co',old.ravel())
   curve.update()
   changed+=1
 assert changed==5
 print('Adjusted camera, frames',np.nonzero(mask)[0][[0,-1]]+1,flush=True)
def resolve_material(original,close):
 # Cross over to the detailed wet surface as the subject comes to within nine metres.
 # Reuse the original pigmentation, microstructure and light group.
 a=original.node_tree
 b=close.node_tree
 src=next(n for n in a.nodes if n.type=='BSDF_PRINCIPLED')
 sea=next(n for n in a.nodes if n.type=='GROUP' and n.node_tree.name.startswith('Sea light'))
 def replicate(n,x,y):
  target=node(b,n.bl_idname,x,y)
  if n.type=='GROUP':target.node_tree=n.node_tree
  elif n.type=='BSDF_PRINCIPLED':
   target.distribution=n.distribution;target.subsurface_method=n.subsurface_method
  for i,so in enumerate(n.inputs):
   t=target.inputs[i]
   if so.is_linked:
    ref=so.links[0].from_socket
    parent=ref.node
    if n.type!='GROUP' and parent==sea:local=light
    else:local=b.nodes[parent.name]
    match=next(q for q in local.outputs if q.identifier==ref.identifier)
    b.links.new(match,t)
   elif hasattr(so,'default_value'):t.default_value=so.default_value
  return target
 light=replicate(sea,797,1410)
 base=replicate(src,1074,1385)
 base.label='Wide view'
 close_node=next(n for n in b.nodes if n.type=='BSDF_PRINCIPLED' and n!=base)
 close_node.label='Close view'
 target=next(n for n in b.nodes if n.type=='OUTPUT_MATERIAL')
 target.location=(1820,508)
 z=mix(b,0.,base,close_node,1510,456)
 z.label='Near the camera'
 connect(b,target,0,z)
 for f,val in [(1,0.),(505,0.),(519,1.),(588,1.),(604,0.)]:
  z.inputs[0].default_value=val
  z.inputs[0].keyframe_insert(data_path='default_value',frame=f,group='Passing the lens')
 b.animation_data.action.name='Overarm • close view'
 close.cycles.emission_sampling='NONE'
def polish(sc):
 owner=choose()
 old=owner.material_slots[0].material
 elements=improve('D')
 resolve_material(old,owner.material_slots[0].material)
 for ob in elements:
  ob['Detail']='Wet strands and beads • passing the lens'
  for frame,hid in [(1,True),(504,True),(505,False),(604,False),(605,True)]:
   for k in ['hide_render','hide_viewport']:
    setattr(ob,k,hid)
    ob.keyframe_insert(data_path=k,frame=frame,group='Camera detail')
  ob.animation_data.action.name='Overarm • fine detail'
 pullfocus(sc)
 sc.frame_set(1)
 bpy.context.view_layer.update()
 return elements
