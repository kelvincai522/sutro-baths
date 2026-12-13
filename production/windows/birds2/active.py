"""Geometry only. Dump the evaluated meshes against the active shot at native shutter times."""
from pathlib import Path
import bpy,numpy as np,time,json,sys,resource
sys.dont_write_bytecode=True
dest=Path(__file__).resolve().parent
sys.path[:0]=[str(dest.parent),str(dest.parent.parent)]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
source=args[0] if args else 'zephyr'
bpy.ops.wm.read_factory_settings(use_empty=True)
import airtrack as strath
module=__import__(source)
sc=bpy.context.scene
t0=time.monotonic()
module.build()
print('elapsed mesh',round(time.monotonic()-t0,3),flush=True)
objects=sorted([o for o in sc.objects if o.type=='MESH'],key=lambda a:a.name)
assert len(objects)==5
out=dest/source;out.mkdir(exist_ok=True)
for i,o in enumerate(objects):
 me=o.data;me.calc_loop_triangles()
 print(o.name,len(me.vertices),len(me.loop_triangles),len(me.shape_keys.key_blocks))
 tri=np.array([t.vertices[:] for t in me.loop_triangles],dtype='i')
 mat=np.array([t.material_index for t in me.loop_triangles],dtype='i')
 mc=np.array([m.diffuse_color[:3] for m in me.materials],dtype='f')
 np.savez(out/('mesh%d.npz'%i),tri=tri,mat=mat,c=mc,materials=[m.name for m in me.materials],rest=[v.co[:] for v in me.vertices])
for o in objects:
 assert not o.data.validate(verbose=True,clean_customdata=False)
 assert o.cycles.use_deform_motion and o.cycles.motion_steps==3
 for data in (o,o.data.shape_keys):
  nkeys=0
  for fc in data.animation_data.action.fcurves:
   assert fc.range()[0]<=.8765 and fc.range()[1]>=288.1235
   nkeys+=len(fc.keyframe_points)
   assert all(h.interpolation=='LINEAR' for h in fc.keyframe_points)
  print(data.name,'keyframe count',nkeys)
cam=bpy.data.objects.new('Temporary camera for checking positions',bpy.data.cameras.new('Flight test'))
sc.collection.objects.link(cam)
strath.keyframes(cam)
sc.camera=cam
dg=bpy.context.evaluated_depsgraph_get()
frames=np.arange(1.,289.,1.)
if 'shutter' in args:
 frames=(frames[:,None]+.1235*np.array([-1.,-.5,0.,.5,1.])).ravel()
if 'check' in args:
 frames=np.arange(1.,289.,1.)[::13]
for f in frames:
 sc.frame_set(int(f),subframe=float(f-int(f)))
 dat={}
 m=np.array(cam.matrix_world)
 dat['eye']=m[:3,3]
 dat['mat']=m[:3,:3]
 dat['lens']=cam.data.lens
 for i,o in enumerate(objects):
  e=o.evaluated_get(dg);nn=len(e.data.vertices)
  v=np.empty((nn,3),dtype='f');e.data.vertices.foreach_get('co',v.ravel())
  assert np.isfinite(v).all() and nn==len(o.data.vertices)
  dat['model%d'%i]=np.array(e.matrix_world).astype('d')
  assert np.linalg.norm(np.array(e.location)-np.array(cam.location))>6.
  if abs(f-round(f))<1.e-7 or (f<140. and i>=3) or (f>176. and i<3):
   dat['body%d'%i]=v
 np.savez(out/('fr%07.3f.npz'%f),**dat)
print('seconds',round(time.monotonic()-t0,3),'peakMB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,flush=True)
