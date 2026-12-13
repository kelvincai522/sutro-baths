import sys,bpy,time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import numpy as np
from slowpull import _BONES,_rows,PARENTS
bpy.ops.wm.read_factory_settings(use_empty=True)
event=['cove','launch']
with bpy.data.libraries.load(str(root/'scene'/'WEIR.blend'),link=False) as (a,b):
 names=[n for n in a.objects if 'Jump into' in n or n.endswith(('• 441','• 442')) or ('Springboard' in n and ('1 •' in n or '6 •' in n))]
 print('roster',names)
 b.objects=[n for n in names if 'performance' not in n]
 for tag in event:
  test=[n for n in a.objects if any(n.startswith(k+tag+'   ') for k in ['Drops and bubbles • ','Sheet • '])]
  if not test:print('missing',tag,[n for n in a.objects if tag in n][:3])
  for s,k in enumerate(['Drops and bubbles • ','Sheet • ']):
   seq=sorted([n for n in test if n.startswith(k)])
   if not seq:continue
   print(tag,s,len(seq),seq[0],seq[-1],flush=True)
   b.objects+=seq[9:10]
 print('maps',[i for i in a.images if 'cove' in i or 'launch' in i])
sc=bpy.context.scene
for o in b.objects:
 sc.collection.objects.link(o)
 if o.parent and o.parent.name not in sc.objects:sc.collection.objects.link(o.parent)
 print(o.name,len(o.data.vertices) if o.type=='MESH' else '-',tuple(np.round(o.location,2)),[m.name for m in o.modifiers],[m.material.name for m in o.material_slots if m.material][:12],flush=True)
for k,tag in enumerate(event):
 o=sc.objects['Jump into the plunge  ·  '+str(k+441)]
 if 'perform' in sys.argv:
  import plunge
  print(plunge.fitted(o,tag))
 rig=o.parent
 act=rig.animation_data.action
 curves={}
 for c in act.fcurves: curves.setdefault(c.data_path, []).append(c)
 frames=_rows(curves['location'][0])[:,0]
 print('actor',tag,rig.name,rig.scale[:],frames[[0,-1]],act.users)
 f=np.arange((-2.,115.)[k],(107.,240.)[k]+.01,.125)
 def read(path, prop):
  if path not in curves:return np.broadcast_to(np.array(prop),(len(f),len(prop))).copy()
  channels=sorted(curves[path], key=lambda c:c.array_index)
  return np.array([[c.evaluate(float(t)) for t in f] for c in channels]).T
 loc=read('location',rig.location)
 rootq=read('rotation_quaternion',rig.rotation_quaternion)
 bones=[rig.pose.bones[name] for name in _BONES]
 paths=[p.path_from_id('rotation_quaternion') for p in bones]
 sk=np.array([[tuple(pb.bone.head_local),tuple(pb.bone.tail_local)] for pb in bones])
 rest=np.stack([np.array(pb.bone.matrix_local.to_3x3()) for pb in bones])
 raw=np.stack([read(path,pb.rotation_quaternion) for path,pb in zip(paths,bones)],axis=1)
 local=raw.copy()
 local[:,:,1:]=np.einsum('tjk,jik->tji',raw[:,:,1:],rest)
 me=o.data
 me.calc_loop_triangles()
 bodyT=np.array([list(t.vertices) for t in me.loop_triangles],dtype='i')
 bodyM=np.array([t.material_index for t in me.loop_triangles],dtype='i')
 np.savez('inlet/'+tag+('_new' if 'perform' in sys.argv else '')+'.npz',f=f,sk=sk,loc=loc,rootq=rootq,local=local,bodyT=bodyT,bodyM=bodyM,bodyV=np.array([tuple(x.co) for x in me.vertices]))
 if 'bake' in sys.argv:
  f=np.arange(*((8.,88.001,.25) if k==0 else (141.,228.001,.25)))
  joints=[];rot=[];field=[]
  at=0
  for t in f:
   sc.frame_set(int(t),subframe=float(t-int(t)))
   d=bpy.context.evaluated_depsgraph_get()
   h=o.evaluated_get(d)
   coord=np.empty(3*len(h.data.vertices),'f')
   h.data.vertices.foreach_get('co',coord)
   A=np.array(h.matrix_world)
   pp=coord.reshape(-1,3).astype('d')@A[:3,:3].T+A[:3,3]
   field.append(np.float32(pp))
   J=np.stack([np.array(h.parent.matrix_world@h.parent.pose.bones[n].matrix) for n in _BONES])
   rot.append(J[:,:3,:3]@np.swapaxes(rest,-1,-2));joints.append(J[:,:3,3])
   if not at%160:print('Vertex bake',tag,t,np.round(pp[:,2].min(),3),len(pp),flush=True)
   at+=1
  np.savez('inlet/'+tag+('_solid' if 'perform' in sys.argv else '_prev')+'.npz',f=f,joints=joints,rot=rot,p=field,sk=sk,bones=_BONES)
