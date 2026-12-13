"""Sample the two groups of scanned beach stones after settling."""
import sys,bpy
from pathlib import Path
from mathutils import Euler
import numpy as np
parent=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(parent))
from breccia import _field,_specimens
bpy.ops.wm.read_factory_settings(use_empty=True)
tags={'Footings and breakwaters • blocks':'set_rocks','Scree • blocks at the foot of the cliff':'worn'}
with bpy.data.libraries.load(str(parent.parent/'scene'/'REACH.blend'),link=False) as (a,b):
 b.objects=[n for n in a.objects if n in tags]
clouds=[];faces=[];names=[];point=[];vols=[]
offset=0
for o in b.objects:
 tag=tags[o.name]
 specimens,_=_specimens(tag)
 objects=sorted(bpy.data.collections['Specimens • '+tag].objects,key=lambda q:q.name)
 data=_field(o.data)
 for xyz,k,scale,angle in zip(*data):
  x,y,z=xyz
  if not(-53<x<-18 and -71<y<-27.5 and z<3.85):continue
  s=specimens[int(k)]
  v=(s*scale)@np.array(Euler(angle,'XYZ').to_matrix()).T+xyz
  me=objects[int(k)].data
  me.calc_loop_triangles()
  f=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',f.ravel())
  clouds.append(v.astype('f'));faces.append(f+offset);offset+=len(v)
  point.append(xyz);vols.append(np.ptp(v,axis=0))
 print('Locations',o.name,len(point),sum(len(j) for j in faces),flush=True)
np.savez(parent/'strand'/'chips.npz',v=np.concatenate(clouds),f=np.concatenate(faces),n=np.array([len(k) for k in clouds]),pos=point,span=vols)
print('extent',np.percentile(vols,[0,50,90,99,100],axis=0))
