import sys,bpy,time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import numpy as np
from slowpull import _BONES, _rows, PARENTS
from onlookers import company
act=company()
print(act.get(443) if isinstance(act,dict) else act[443])
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(root/'scene'/'WEIR.blend'),link=False) as (a,b):
 b.objects=[n for n in a.objects if n in ('The flying rings  ·  443','Pair of flying rings • 62.43m') or '• 443' in n]
 print([n for n in a.objects if '62.43' in n or '443' in n or 'flying ring' in n.lower() or 'off the ring' in n.lower()])
 b.node_groups=[n for n in a.node_groups if n.startswith('The high platform • change of area')]
sc=bpy.context.scene
for o in b.objects:
 sc.collection.objects.link(o)
 if o.parent and o.parent.name not in sc.objects:sc.collection.objects.link(o.parent)
 print(o.name,[m.name for m in o.modifiers],[m.material.name for m in o.material_slots if m.material],len(o.data.vertices) if o.type=='MESH' else None)
body=sc.objects['The flying rings  ·  443']
ring=next(o for o in sc.objects if '62.43' in o.name)
if 'change' in sys.argv:
 import belay
 print(belay.apply(sc))
 print(belay.verify(sc))
rig=body.parent
act=rig.animation_data.action
print(rig.name,rig.scale[:],act.name,act.users)
curves={}
for c in act.fcurves: curves.setdefault(c.data_path, []).append(c)
frames=_rows(curves['location'][0])[:,0]
print('original frames',frames[(frames>566)&(frames<608)][::4])
f=np.arange(525.,656.001,.125)
def read(path, prop):
 if path not in curves:return np.broadcast_to(np.array(prop),(len(f),len(prop))).copy()
 channels=sorted(curves[path], key=lambda c:c.array_index)
 return np.array([[c.evaluate(float(t)) for c in channels] for t in f])
loc=read('location',rig.location)
rootq=read('rotation_quaternion',rig.rotation_quaternion)
bones=[rig.pose.bones[name] for name in _BONES]
paths=[p.path_from_id('rotation_quaternion') for p in bones]
sk=np.array([[tuple(pb.bone.head_local),tuple(pb.bone.tail_local)] for pb in bones])
rest=np.stack([np.array(pb.bone.matrix_local.to_3x3()) for pb in bones])
raw=np.stack([read(path,pb.rotation_quaternion) for path,pb in zip(paths,bones)],axis=1)
local=raw.copy()
local[:,:,1:]=np.einsum('tjk,jik->tji',raw[:,:,1:],rest)
c=next(c for c in ring.animation_data.action.fcurves if c.data_path=='rotation_euler' and c.array_index==1)
angle=np.array([c.evaluate(float(t)) for t in f])
p=np.array(ring.location)
print('beam',p,angle.max(),angle.min(),len(local))
np.savez('pummel/'+('new' if 'change' in sys.argv else 'old')+'.npz',f=f,sk=sk,loc=loc,rootq=rootq,local=local,angle=angle,p=p)
if 'hands' in sys.argv:
 import math
 def coords(o):
  a=np.empty(3*len(o.data.vertices),'f');o.data.vertices.foreach_get('co',a)
  return a.reshape(-1,3).astype(float)
 v=coords(ring);v0=coords(body)
 f=np.unique(np.r_[np.arange(535.,593.,3.5),np.arange(593.,601.25,.125),np.arange(601.5,608.001,.5)])
 tips=[];grips=[]
 if 'bank' in sys.argv:f=np.unique(np.r_[np.arange(593.75,599.806,1./32.)]);bank=[];rot=[]
 for n,t in enumerate(f):
  sc.frame_set(int(t),subframe=float(t-int(t)))
  D=bpy.context.evaluated_depsgraph_get()
  ri=ring.evaluated_get(D)
  bu=body.evaluated_get(D)
  local=np.array(ri.matrix_world.inverted()@bu.matrix_world)
  h=coords(bu)@local[:3,:3].T+local[:3,3];rw=coords(ri)
  assert len(h)==len(v0)
  row=[]
  for j,s in enumerate([1,-1]):
   center=np.array([-.117,-s*.304,2.722+(.062 if j else 0)-7.193-.137])
   k=(np.linalg.norm(v-center,axis=1)<.181)&(v[:,2]<center[2]+.115)
   x=v[k];y=rw[k]
   u,e,vh=np.linalg.svd((x-x.mean(0)).T@(y-y.mean(0)))
   g=(h-y.mean(0))@(u@vh).T+x.mean(0)-center
   r=np.hypot(np.hypot(g[:,0],g[:,2])-.148,g[:,1])
   near=(v0[:,0]*s>.335)
   if 'bank' in sys.argv:
    bank.append(g[near].astype('f'));rot.append((u@vh)@local[:3,:3]);
   row.extend([r[near].min()*1.e3,int(np.sum(r[near]<.02)),int(np.sum(r[near]<.012)),int(np.sum(r[near]<.0265))])
   if t==f[0]:tips.append(np.where(near)[0])
  grips.append(row)
  if n%30==0:print('palms',t,row,flush=True)
 np.savez('pummel/grips'+('new' if 'change' in sys.argv else 'old')+'.npz',f=f,g=grips)
 if 'bank' in sys.argv:
  for k,s in enumerate([1,-1]):
   ii=np.flatnonzero(v0[:,0]*s>.335)
   np.savez('pummel/bank%d.npz'%k,f=f,g=np.stack(bank[k::2]),rot=np.stack(rot[k::2]),ii=ii,maxidx=len(v0),rest=v0[ii],faces=np.array([list(a.vertices) for a in body.data.polygons if len(a.vertices)==3],dtype='i'))
