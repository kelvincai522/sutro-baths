"""Foreground details for the two spring divers and two toboggan rides."""
from bathfinish import *
from castdetails import ROLES
def combing(role):
 colors={
 'Approach':['#191412','#302321','#463025','#594333'],
 'Toboggan':['#271a17','#38231e','#4c3423','#735035'],
 'Swan':['#140f11','#221815','#38241b','#53382c'],
 'Warm plunge':['#0d0b0d','#181215','#2a1a17','#3a2a1d']
 }
 out=[]
 for j,col in enumerate(colors[role]):
  m,t=mat(role+' • wet strands %d'%j,col)
  p=bsdf(t,col,.36-.022*j,coat=.049+.007*j,spec=.402)
  connect(t,p,'Coat Roughness',.198)
  connect(t,p,'Anisotropic',.286)
  finish(t,p);out.append(m)
 return out+[droplets(.21)]
def near(ole,role,new,active):
 n=next(n for n in new.node_tree.nodes if n.type=='MIX_SHADER')
 ac=new.node_tree.animation_data.action
 ac.name=role+' • wet skin'
 assert len(ac.fcurves)==1
 a,b,c,d=active
 fc=ac.fcurves[0]
 assert len(fc.keyframe_points)==5
 # Re-insert the keys to get smooth auto handles in the new timing.
 fc.keyframe_points.clear()
 for f,v in ((1,0.),(a,0.),(b,1.),(c,1.),(d,0.)):
  pt=fc.keyframe_points.insert(f,v,options={'FAST'})
  pt.interpolation='BEZIER'
  pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
 fc.update()
def dress(role):
 name,key,seed,*active=ROLES[role]
 a,b,c,d=active
 owner=bpy.data.objects.get(name)
 if owner is None:
  print('Candidates',[(repr(t.name),t.type) for t in bpy.data.objects if name[-2:] in t.name][:50],flush=True)
 assert owner and owner.type=='MESH',(role,name)
 base=owner.material_slots[0].material
 assert owner.material_slots[0].link=='OBJECT'
 assert owner.data.name.startswith("Study · "+key) or len(np.load(ROOT/'geometry'/'people'/(key+'.npz'))['v'])==len(owner.data.vertices)
 print('Preparing',role,key,name,len(owner.data.vertices),base.name,owner.material_slots[5].material.name,flush=True)
 sunlit=role in ('Approach','Swan')
 trickle=.278 if sunlit else .321
 tone=(.954,.924,.899) if sunlit else (.928,.887,.849)
 m=tidecoat(owner,trickle,tone,.183,fade=.64 if sunlit else .708)
 m.name=role+' • close view'
 resolve_material(base,m)
 near(owner,role,m,active)
 ob=linkup(owner,role+' • hair and beads','swept_'+key,combing(role))
 ob['Detail']='Hair groom, brows and skin droplets moving with the rig.'
 for f,hid in ((1,True),(a-1,True),(a,False),(d,False),(d+1,True)):
  for k in ['hide_render','hide_viewport']:
   setattr(ob,k,hid)
   ob.keyframe_insert(data_path=k,frame=f,group='Near the action')
 ob.animation_data.action.name=role+' • fine detail'
 return ob
def assemble(sc):
 sc.frame_set(1)
 obs=[dress(k) for k in ROLES]
 sc.frame_set(1)
 bpy.context.view_layer.update()
 return obs
