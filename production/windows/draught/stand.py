from pathlib import Path
import sys,bpy
d=Path(__file__).resolve().parent
root=d.parents[1]
sys.path[:0]=[str(d.parent),str(root)]
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(root/'scene'/'SALT.blend'),load_ui=True,use_scripts=False)
from airtrack import *
import shopfront,sluice
sc=scene;gpu()
for name in ['Catch basin and outfall','Basin road • wave works']:
 bpy.data.objects.remove(sc.objects[name],do_unlink=True)
shopfront.engine=lambda:None
shopfront.palette()
shopfront.station();sluice.check(sc)
cam=sc.camera;cam.animation_data_clear();cam.data.animation_data_clear()
cam.data.lens=79.2;cam.data.dof.aperture_fstop=8.46
cam.rotation_mode='QUATERNION'
sc.cycles.samples=64;sc.cycles.adaptive_min_samples=12;sc.cycles.adaptive_threshold=.029
sc.cycles.denoising_use_gpu=True
sc.render.resolution_x=1728;sc.render.resolution_y=842;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='OPEN_EXR'
sc.render.film_transparent=False
out=root/'previews'/'shore'/args[0];out.mkdir(exist_ok=True,parents=True)
for f in map(int,args[1:]):
 sc.frame_set(f)
 p,_,_,_=camera_pose(float(f))
 if f<170:p+=V((4.834,7.652,-9.934));cam.data.lens=117.
 else:cam.data.lens=79.2
 aim=V((-35.99,97.684,8.226))
 cam.location=p;cam.rotation_quaternion=(aim-p).to_track_quat('-Z','Y')
 cam.data.dof.focus_distance=(aim-p).length
 shot(sc,out/f'{f:04d}.exr')
