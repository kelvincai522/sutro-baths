from pathlib import Path
import bpy,sys
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D.parent),str(D.parents[1])]
bpy.ops.wm.read_factory_settings(use_empty=True)
from airtrack import *
import shopfront,timberend
cam=configure();sun()
shopfront.house()
timberend.build()
for q in bpy.data.materials:
 if q.use_nodes:assert all(l.is_valid for l in q.node_tree.links),q.name
for i in range(1,289):
 p,q,l,d=camera_pose(i)
 scene.frame_set(i)
 assert (cam.location-p).length<.0005 and abs(cam.rotation_quaternion.dot(q))>.9999995
print('Materials',len(bpy.data.materials),'Rasters',len(bpy.data.images),'Objects',len(bpy.data.objects),'Faces',sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH'),flush=True)
