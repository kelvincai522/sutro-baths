from pathlib import Path
import bpy,sys,numpy as np,json
from mathutils import Vector as V,Euler
from bpy_extras.object_utils import world_to_camera_view
here=Path.cwd();sys.path[:0]=[str(here/'windows'),str(here)]
import stonewall as sw
s=bpy.context.scene
ob=s.objects[sw.FIELD];p,i,r,rot=sw.pack._field(ob.data)
lib=list(bpy.data.collections[sw.SCANS].objects)
pack={}
for j,o in enumerate(lib):
 assert int(o.name[3:6])==j
 v=sw.pack._read(o.data.vertices,'co')
 pack['v'+str(j)]=v;pack['name'+str(j)]=o.name
 o.data.calc_loop_triangles()
 idx=np.empty((len(o.data.loop_triangles),3),'i')
 o.data.loop_triangles.foreach_get('vertices',idx.ravel());pack['f'+str(j)]=idx
 print('Key',j,o.name.split(' • ')[-1],np.ptp(v,axis=0).round(2),np.mean(v,axis=0).round(3))
pack['rot']=np.array([np.array(Euler(t).to_matrix()) for t in rot]);pack['pos']=p;pack['i']=i;pack['scale']=r;pack['euler']=rot
for f in (1,9,29,48,72,86,103,121,135,149,159,174,194,209,223,238,244,259,279,288):
 s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get();cam=s.camera
 K=cam.calc_matrix_camera(dep,x=3840,y=2160)
 P=np.array(K)@np.linalg.inv(np.array(cam.matrix_world))
 pack['C'+str(f)]=np.array(cam.matrix_world.translation)
 pack['P'+str(f)]=P
 xyz=P[:3,:3]@p[9681]+P[:3,3]
 den=P[3,:3]@p[9681]+P[3,3]
 print('Trace',f,round((1.+xyz[0]/den)*1920),round((1.-xyz[1]/den)*1080),round(den,2))
np.savez('riprap/faces.npz',**pack)
