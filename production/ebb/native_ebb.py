"""Read-only independent native checks of the packaged take and contact table."""
import bpy
import os
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from toboggan import _rows
import shallows
import ebb

def inventory(body):
 me=body.data
 return (len(me.vertices),len(me.polygons),len(me.edges),
         tuple((x.name,x.domain,x.data_type) for x in me.attributes),
         tuple(m.material.name for m in body.material_slots),
         tuple(v.name for v in body.vertex_groups),
         tuple((m.name,m.type) for m in body.modifiers))
def object_keys(owner):
 if owner.animation_data and owner.animation_data.action:
  return {(c.data_path,c.array_index):_rows(c) for c in owner.animation_data.action.fcurves}
 return {}
def equals(a,b):
 assert set(a)==set(b)
 for k in a:assert np.array_equal(a[k],b[k]),k
def curves_at(owner,frames):
 action=owner.animation_data.action
 return {(c.data_path,c.array_index):np.array([c.evaluate(t) for t in frames],dtype='f') for c in action.fcurves}
def contacts(tag,data):
 q=tag+' verification'
 f=data['f']
 uv=[]
 # Reproduce the surface tracks used by the opening wave solve,
 # independently through the F-Curves and through the evaluated mesh.
 for k,(n,body) in enumerate(zip(ACTORS,cast)):
  source=shallows.contact(body.parent)
  check=data[tag][k,::2,:16]
  e=np.max(abs(source[:len(check)]-check))
  print(tag,n,'first 16 max error micrometres',e*1e6)
  assert e<1.5e-5
  ix=data[tag+'_index'][k,:,16:]
  assert np.all(ix>=0) and np.all(ix<len(body.data.vertices))
  native=[]
  for i,t in enumerate(f):
   dg=take(float(t))
   vert=xyz(body,dg,True)[ix[i]]
   assert np.array_equal(vert,data[tag][k,i,16:]),(n,t)
   if t<=90. and t==int(t):
    points=data[tag][k,i]
    campts=np.array([tuple(world_to_camera_view(sc,cam,Vector(p))) for p in points])
    uv0=np.column_stack([campts[:,0]*3840.,(1.-campts[:,1])*2160.,campts[:,2]])
    native.append(uv0)
  uv.append(np.stack(native))
 stamp('verified',tag,'mesh tracks')
 return np.stack(uv)
def capture(tests):
 result=[]
 for t in tests:
  dg=take(t)
  result.append([xyz(body,dg,True) for body in cast])
 return result
def run(ctx):
 globals().update(ctx)
 base=os.getenv('CATALOG','candidate')
 d=dict(np.load(TMP/(base+'.npz')))
 assert list(ACTORS)==d['ids'].tolist()
 print('solver',ebb.__file__,'table',base,flush=True)
 original_objects=set(sc.objects)
 original_data=[inventory(ob) for ob in cast]
 original_mesh=[ob.copy() for ob in cast]
 pristine_keys=[object_keys(ob) for ob in (*cast,cam,cam.data)]
 root=[ob.parent for ob in cast]
 static_feet=[{ob.pose.bones[n].path_from_id('rotation_quaternion'):tuple(ob.pose.bones[n].rotation_quaternion) for n in ('Foot.L','Foot.R')} for ob in root]
 stamps=np.arange(119.,1440.01,.25)
 curves=[curves_at(ob,stamps) for ob in root]
 rows=[object_keys(ob) for ob in root]
 testf=[119.,119.0625,119.125,119.5,124.625,131.625,138.75,146.,155.5,161.9375,162.,162.0625,162.5,163.75,195.,244.5,471.25,501.,822.,1346.25,1440.]
 before=capture(testf)
 stamp('cached',sum(sum(len(row) for row in c.values()) for c in curves),'source samples')
 old=contacts('old',d)
 print(ebb.apply(sc),flush=True)
 stamp('solver applied')
 after=capture(testf)
 assert original_objects==set(sc.objects)
 for o,original in zip((*cast,cam,cam.data),pristine_keys):equals(original,object_keys(o))
 for i,n in enumerate(ACTORS):
  a,b=cast[i],original_mesh[i]
  assert inventory(a)==original_data[i]
  assert a.data!=b.data and b.data.shape_keys is None
  assert np.array_equal(xyz(a),xyz(b))
  assert all(np.array_equal(x[i],y[i]) for x,y in zip(before,after))
  q=curves_at(root[i],stamps)
  for key,value in curves[i].items():
   assert np.array_equal(value,q[key]),(n,key,stamps[np.flatnonzero(value!=q[key])[0]])
  for key in set(q)-set(curves[i]):
   assert key[0] in static_feet[i] and np.all(q[key]==static_feet[i][key[0]][key[1]])
  new=object_keys(root[i])
  for key,value in rows[i].items():
   aa=value[value[:,0]>=119.]
   bb=new[key][new[key][:,0]>=119.]
   assert np.array_equal(aa,bb),(n,key)
  keys=a.data.shape_keys
  assert len(keys.key_blocks)==8
  for c in keys.animation_data.action.fcurves:
   assert c.evaluate(119.)==0. and c.evaluate(1440.)==0.
   assert c.keyframe_points[-1].co.x<=119.
  print('verified full later curves, body, materials, attributes and camera',n)
 del before,after
 times=[-1.,.0,.125,.25,.50,.625,.75,.875,.9375,.999,1.]
 first=capture(times)
 assert all(np.array_equal(p,m) for z in first for p,m in zip(z,first[-1]))
 stamp('checked opening hold',len(times),'times')
 new=contacts('new',d)
 np.savez(TMP/'projection.npz',f=np.arange(1,91),ids=d['ids'],old=old,new=new)
 stamp('verified contacts, opening, F119 onward, curve keys and camera')
