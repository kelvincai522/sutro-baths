import sys,bpy,json
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
folder=Path(__file__).resolve().parent
root=folder.parent
sys.path[:0]=[str(root),str(folder)]
people={int(i['seed']):i['name'] for i in json.loads((root/'geometry/perf/north.json').read_text())['people']}
def subset(many=(141,142),extra=(),src='TOWER',subset=False):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 with bpy.data.libraries.load(str(root/('gentleman' if subset else 'scene')/(src+'.blend')),link=False) as (a,b):
  wanted=[people[k] for k in many]+['North gallery • dress details '+str(k) for k in many]+['Atelier • millinery and hair '+str(k) for k in many]+list(extra)
  b.objects=[n for n in a.objects if n in wanted]
  if not subset: print('Others',[n for n in a.objects if (' 142' in n or ' 141' in n or 'clock' in n.lower() or 'rail' in n.lower() and 'gallery' in n.lower()) and n not in wanted][:100])
 for o in b.objects:
  sc.collection.objects.link(o)
  if o.parent and o.parent.name not in sc.objects:sc.collection.objects.link(o.parent)
 sc.frame_set(978);bpy.context.view_layer.update()
 return sc
def coords(o,world=True):
 v=np.empty((len(o.data.vertices),3),'f')
 o.data.vertices.foreach_get('co',v.ravel())
 M=np.array(o.matrix_world)
 return v@M[:3,:3].T+M[:3,3] if world else v
def setframe(sc,f):
 sc.frame_set(int(f),subframe=f-int(f));return bpy.context.evaluated_depsgraph_get()
def dump(sc,tag,frames=(950,955,960,965,970,975,980,985,990,995,1000,1005,1010,1015,1020,1025,1030,1035,1040,1045,1049),ks=(141,142)):
 data={}
 for k in ks:
  o=sc.objects[people[k]]
  rig=o.parent;me=o.data
  names=[g.name for g in o.vertex_groups]
  assert len(names)==25
  data[f'{k}sk']=np.array([[rig.data.bones[n].head_local,rig.data.bones[n].tail_local] for n in names])
  data[f'{k}v']=coords(o,False)
  data[f'{k}names']=np.array(names)
  data[f'{k}rest']=np.array([np.array(rig.data.bones[n].matrix_local) for n in names])
  tris=np.empty((len(me.polygons),3),'i');me.polygons.foreach_get('vertices',tris.ravel());data[f'{k}tri']=tris
  ma=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',ma);data[f'{k}ma']=ma
  w=np.zeros((len(me.vertices),25),'f')
  for v in me.vertices:
   for g in v.groups:w[v.index,g.group]=g.weight
  data[f'{k}w']=w
 for f in frames:
  dg=setframe(sc,f)
  for k in ks:
   o=sc.objects[people[k]]
   obj=o.evaluated_get(dg);p=coords(obj)
   data[f'{k}p{f}']=p.astype('f')
   rig=o.parent.evaluated_get(dg)
   M=np.array(rig.matrix_world)
   data[f'{k}R{f}']=M
   data[f'{k}B{f}']=np.array([np.array(rig.pose.bones[n].matrix) for n in data[f'{k}names']])
 np.savez(folder/(tag+'.npz'),**data)
