"""Short stereoscopic motion study. Preserve the real world time, including all half frames."""
from pathlib import Path
import sys,os,bpy,numpy as np,time,json,hashlib
from math import radians
from mathutils import Matrix,Vector
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import rendering
argv=sys.argv[sys.argv.index('--')+1:]
def arg(k,d):
 return argv[argv.index(k)+1] if k in argv else d
probe='depth' in argv
dry='dry' in argv
benchmark='test' in argv
prod='start' in argv
mode='depth' if probe else 'try' if benchmark else ('shots' if prod else 'proof')
start=time.perf_counter()
def elapsed():return time.perf_counter()-start
src=root/'scene'/'BRINE.blend'
out=root/'motion3d'/arg('tag',mode);out.mkdir(parents=True,exist_ok=True)
ref=np.load(root/'geometry'/'sub8.npy')
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
rendering.gpu()
s=bpy.context.scene;r=s.render;c=s.cycles
camera=s.camera
optics=camera.data
st=optics.stereo
assert s.frame_start==1 and s.frame_end==1440
assert r.frame_map_old==r.frame_map_new
r.frame_map_old=1
r.frame_map_new=2
r.fps=48
r.fps_base=1.
s.frame_start=770;s.frame_end=1153
r.use_sequencer=False
r.use_compositing=False
r.resolution_percentage=100
w=int(arg('w',416 if probe else 1920))
r.resolution_x=w;r.resolution_y=w*9//16
r.use_border=False
r.use_persistent_data=True
r.use_motion_blur=not probe
r.motion_blur_shutter=float(arg('shutter',.328))
r.image_settings.file_format='OPEN_EXR_MULTILAYER' if probe else 'OPEN_EXR'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='32' if probe else '16'
r.image_settings.exr_codec='ZIP' if probe else 'PIZ'
r.use_multiview=not probe
if not probe:
 r.views_format='STEREO_3D'
 r.image_settings.views_format='INDIVIDUAL'
 for n,v in enumerate(r.views):
  v.use=n<2
  if n<2:v.file_suffix='_L' if n==0 else '_R'
 st.convergence_mode='OFFAXIS'
 st.pivot='CENTER'
 st.use_spherical_stereo=False
 print('Rendered views',[(v.name,v.file_suffix,v.use) for v in r.views],flush=True)
c.use_animated_seed=False
c.samples=int(arg('s',1 if probe else 64))
c.adaptive_min_samples=int(arg('min',0 if probe else 10))
c.adaptive_threshold=float(arg('thr',.04 if probe else .034))
c.use_adaptive_sampling=not probe
c.use_denoising=not probe
if probe:
 c.max_bounces=1;s.view_layers[0].use_pass_z=True
 optics.dof.use_dof=False
else:
 c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=True
def status(frame):
 s.frame_set(frame)
 bpy.context.view_layer.update()
 t=frame*.5
 v=(ref[int(t)-1] if float(t).is_integer() else (ref[int(t)-1]+ref[int(t)])*.5)
 q=(Matrix.Rotation(-radians(v[3]),3,'Z')@Matrix.Rotation(radians(v[4]+90),3,'X')@Matrix.Rotation(radians(v[5]),3,'Z')).to_quaternion()
 assert abs(s.frame_current_final-t)<.00001,(s.frame_current_final,t)
 assert np.allclose(camera.location,v[:3],atol=.00012),(t,camera.location,v[:3])
 assert abs(camera.matrix_world.to_quaternion().dot(q))>.99999875,(t,camera.matrix_world.to_quaternion(),q)
 assert abs(optics.lens-v[6])<.0005
 assert abs(optics.dof.focus_distance-v[7])<.0005
 return dict(timestamp=frame,frame=t,location=list(camera.location),orientation=list(camera.matrix_world.to_quaternion()),sensor=optics.sensor_width,lens=optics.lens,focus=optics.dof.focus_distance,aperture=optics.dof.aperture_fstop,clip=optics.clip_start)
def outpath(i):return out/('%04d'%i)
if probe:
 # Depth measurements on either side of the two wet transitions.
 selected=[385,396,405,414,420,425,430,434,438,441,443,444,445,446,447,448,449,451,453,456,460,463,465,467,470,475,481,488,496,504,512,516,520,522,524,526,528,531,534,539,546,555,564,576.5]
 steps=[int(2*i) for i in selected]
else:
 steps=list(range(int(arg('start',770)),1+int(arg('end',1153)),int(arg('step',1))))
 if benchmark:
  steps=[828,829,830,896,909,910,911,912,913,914,915,972,1049,1050,1051,1112,1131]
 if dry and not prod:steps=[770,827,828,829,887,889,890,891,911,912,915,924,925,936,980,1051,1056,1098,1102,1119,1131,1153]
if arg('ids',''):steps=list(map(int,arg('ids','').split(',')))
basepath=root/'motion3d'/'rig.json'
if not probe and not dry:rig=json.loads(basepath.read_text())
else:rig={str(i):[.020,1.29] for i in steps}
print('Projection',w,c.samples,c.adaptive_min_samples,c.adaptive_threshold,mode,dry,len(steps),flush=True)
times=[]
for i in steps:
 if (root/'logs'/'immersion.stop').exists():raise RuntimeError('Stopped by request')
 name=outpath(i)
 report=name.with_suffix('.json')
 exts=['.exr'] if probe else ['_L.exr','_R.exr']
 files=[Path(str(name)+k) for k in exts]
 if not dry and report.is_file() and all(f.is_file() for f in files):
  prev=json.loads(report.read_text())
  assert prev['timestamp']==i and prev['samples']==c.samples and prev['width']==w
  assert abs(prev['span']-rig[str(i)][0])<1.e-7
  if 'redo' not in argv:continue
 m=status(i)
 st.interocular_distance,st.convergence_distance=rig[str(i)]
 m.update(span=st.interocular_distance,convergence=st.convergence_distance,remap=[r.frame_map_old,r.frame_map_new],width=w,height=w*9//16,samples=c.samples,adaptive=[c.adaptive_min_samples,c.adaptive_threshold],shutter=r.motion_blur_shutter)
 print('Motion frame',i,m['frame'],'span %.4f conv %.3f lens %.2f focus %.2f'%(m['span'],m['convergence'],m['lens'],m['focus']),flush=True)
 if dry:continue
 bt=time.perf_counter()
 stage=out/('.partial-%04d'%i)
 rendering.shot(s,str(stage)+'.exr')
 for e,fp in zip(exts,files):
  tmp=Path(str(stage)+e)
  assert tmp.is_file(),str(tmp)
  tmp.replace(fp)
 m.update(took=time.perf_counter()-bt,hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in files])
 assert len(files)==len(set(m['hashes']))
 times.append(m['took'])
 report.write_text(json.dumps(m,indent=1)+'\n')
 print('Projected',i,'time',round(m['took'],2),'running',round(elapsed(),1),'mean',round(np.mean(times),2),flush=True)
print('Projected the last exposure',len(times),round(elapsed(),1))
