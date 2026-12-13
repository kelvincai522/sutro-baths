from pathlib import Path
import bpy,sys,numpy as np,json
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
here=Path.cwd();sys.path[:0]=[str(here/'windows'),str(here)]
import stonewall as sw
s=bpy.context.scene
for tag in sys.argv[sys.argv.index('--')+1:]:
 m=__import__(tag)
 print(tag,m.apply(s),m.verify(s))
s.frame_set(279);s.camera.data.dof.use_dof=False
print('SCENE',[(o.name,o.type,o.hide_render) for o in s.objects])
dep=bpy.context.evaluated_depsgraph_get()
ob=s.objects[sw.FIELD];p,i,r,rot=sw.pack._field(ob.data)
print('Field',len(p),ob[sw.FIRST],ob[sw.COUNT],ob.matrix_world)
cam=s.camera;tip=cam.matrix_world.translation
a,d,c,b=[cam.matrix_world@q for q in cam.data.view_frame(scene=s)]
def ray(x,y):
 u,v=x/3840.,1.-y/2160.
 end=(a*u+b*(1.-u))*v+(d*u+c*(1.-u))*(1.-v)
 ok,pt,norm,k,obj,M=s.ray_cast(dep,tip,end-tip)
 if not ok:return (-1,'Empty')
 mat=M.translation
 if obj.name!=sw.FIELD and obj.type=="MESH" and "Stone" in obj.data.attributes:
  pp,ii,rr,rrr=sw.pack._field(obj.data);dist2=np.linalg.norm(pp-np.asarray(mat),axis=-1);jj=int(dist2.argmin());return (jj,obj.name,float(dist2[jj]),int(ii[jj]),np.round(pp[jj],2).tolist())
 dist=np.linalg.norm(p-np.asarray(mat),axis=-1)
 idx=int(dist.argmin())
 return (idx,obj.name,round(float(dist[idx]),4),int(i[idx]),np.round(p[idx],2).tolist(),np.round(r[idx],2).tolist(),np.round(rot[idx],2).tolist(),np.round(pt,2).tolist())
for o in s.objects:
 if o.type=='MESH':
  print(o.name,len(o.data.vertices),len(o.data.polygons),list(o.data.attributes.keys())[:12],flush=True)
  if "Stone" in o.data.attributes:
   q=sw.pack._field(o.data);print("Cloud",o.name,q[0].min(0),q[0].max(0),q[1].min(),q[1].max(),flush=True)
   np.savez(here/'glen'/(o.name.split(' •')[0]+'.npz'),p=q[0],i=q[1],s=q[2],t=q[3])
for k,x,y in [(279,985,644),(279,922,738),(279,545,656),(279,1669,1081),(279,2653,1140),(279,2615,1237),(279,2492,1391)]:
 print('RAY',x,y,ray(x,y),flush=True)
