"""Render a range directly from the portable project, only committing complete frames."""
import os, sys, bpy, time, json, datetime, resource
from pathlib import Path
sys.path.insert(0,os.getcwd())
import rendering
root=Path(__file__).resolve().parent
argv=sys.argv[sys.argv.index('--')+1:]
def arg(s,v):
 if s in argv:return argv[argv.index(s)+1]
 return v
def log(s):print('PHOTOGRAPHY  '+str(s),flush=True)
def tim():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def frames():
 if 'fr' in argv:return [int(x) for x in arg('fr','').split(',')]
 if 'sec' in argv:return [round(float(x)*24)+1 for x in arg('sec','').split(',')]
 return list(range(int(arg('start',1)),int(arg('end',1440))+1,int(arg('step',1))))
t0=time.perf_counter()
tag=arg('name','UHD')
src=(root/arg('file','scene/STUDY.blend')).resolve()
log(f'Reading {src} {tim()}')
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=bpy.context.scene
assert bool(sc.camera)
im=[i for i in bpy.data.images if i.users and i.source=='FILE']
bad=[i.name for i in im if not i.packed_file or not i.filepath.startswith('//Packed/')]
if bad:raise ValueError('Missing pack data '+str(bad))
if bpy.data.libraries:raise ValueError('External library')
if [a for a in bpy.data.actions if not a.is_action_layered]:log('Legacy actions present')
log(f'Opened in {time.perf_counter()-t0:.3f}s  | {len(im)} packed images  | {len(bpy.data.objects)} objects  | {len(bpy.data.actions)} actions  | {len(bpy.data.collections)} collections')
log(f'{sc.name}  |  {str(sc.get("Players"))} people  |  {len(sc.timeline_markers)} marks  |  {sc.frame_start}..{sc.frame_end}  |  {sc.render.resolution_x} x {sc.render.resolution_y} at {sc.render.resolution_percentage}%')
log(f'{sc.view_settings.view_transform}, {sc.view_settings.look}  |  exposure {sc.view_settings.exposure}  |  {sc.render.engine}  |  {sc.render.image_settings.file_format}')
if 'verify' in argv:
 for f in frames():
  sc.frame_set(f)
  log('%d  Eye %s // %.3f mm T %.3f'%(f,tuple(round(t,3) for t in sc.camera.location),sc.camera.data.lens,sc.camera.data.dof.aperture_fstop))
else:
 rendering.gpu()
 if "tune" in argv:
  from optical_tests import optimise
  optimise(sc,argv)
 r=sc.render
 c=sc.cycles
 r.resolution_x=int(arg('w',r.resolution_x))
 r.resolution_y=round(r.resolution_x*9/16)
 r.resolution_percentage=100
 c.samples=int(arg('s',c.samples))
 c.adaptive_threshold=float(arg('ad',c.adaptive_threshold))
 c.adaptive_min_samples=int(arg('lo',c.adaptive_min_samples))
 if 'noblur' in argv:r.use_motion_blur=False
 if 'blur' in argv:r.use_motion_blur=True
 if 'shutter' in argv:r.motion_blur_shutter=float(arg('shutter',.294))
 output='JPEG' if 'jpeg' in argv else 'OPEN_EXR'
 ext='.jpg' if output=='JPEG' else '.exr'
 def setup(fmt):
  i=r.image_settings;i.file_format=fmt;i.color_mode='RGB'
  if fmt=='JPEG':i.quality=int(arg('q',97))
  else:i.color_depth='16';i.exr_codec='PIZ'
 setup(output)
 fileBase=(root/arg('dir','previews' if output=='JPEG' else 'frames')/tag).resolve()
 fileBase.mkdir(parents=True,exist_ok=True)
 log(f'Shot settings • {r.resolution_x} x {r.resolution_y}, {c.samples} cycles, {c.adaptive_threshold:.5f}, min {c.adaptive_min_samples}, blur {r.use_motion_blur} {r.motion_blur_shutter:.4f}, {c.use_denoising} {c.denoiser} on GPU {c.denoising_use_gpu}  •  {output} {fileBase}')
 times=[];fs=frames();total=len(fs)
 stopfile=root/'logs'/(tag+'.stop')
 for ix,f in enumerate(fs):
  if stopfile.is_file() or (root/'logs'/(os.environ.get('LOAD_LANE',tag)+'.stop')).is_file():
   log('Stopped at request');break
  p0=time.perf_counter()
  dst=fileBase/('%04d%s'%(f,ext))
  if 'redo' not in argv and dst.exists() and dst.stat().st_size>512:
   continue
  log(f'{tim()}  | Start  {f:04d}')
  sc.frame_set(f)
  tmp=fileBase/('.partial-%04d%s'%(f,ext))
  rendering.shot(sc,str(tmp))
  secs=time.perf_counter()-p0
  assert tmp.is_file() and tmp.stat().st_size>512
  sz=tmp.stat().st_size
  if 'proof' in argv and output!='JPEG':
   result=bpy.data.images.get('Render Result')
   setup('JPEG');result.save_render(str(dst.with_suffix('.jpg')),scene=sc)
   setup(output)
  os.replace(tmp,dst)
  times.append(time.perf_counter()-p0)
  peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1.e6
  record=dict(frame=f,end=tim(),seconds=round(times[-1],3),render=round(secs,3),rssGB=round(peak,3),bytes=sz)
  with open(root/'logs'/(tag+'-progress.jsonl'),'a') as logf:
   logf.write(json.dumps(record)+'\n')
  avg=sum(times)/len(times)
  tavg=sum(times[-100:])/len(times[-100:])
  log(f"{tim()}  | Saved  {f:04d}  | {ix+1}/{total}  | {times[-1]:.2f}s  | avg {avg:.2f}s  last 100 avg {tavg:.2f}s  | RSS peak {peak:.2f} GB  | {sz/1e6:.1f} MB  | approx {tavg*(total-ix-1)/3600:.2f} h remaining")
 log(f'Completed {len(times)} exposures in {time.perf_counter()-t0:.2f}s')
