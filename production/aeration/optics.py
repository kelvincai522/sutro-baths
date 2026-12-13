from pathlib import Path
import sys,numpy as np,os,bpy,resource
from mathutils import Vector as V
R=Path.cwd();D=R/'aeration';sys.path[:0]=[str(R),str(D)]
import aeration,rendering,cling,spindrift as sd
from impact import native as entry

bpy.ops.wm.read_factory_settings(use_empty=True)
args=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene
s.render.fps=24;s.frame_end=1440
def say(text):
 print('Measure',text,' • current peak MiB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024.,1),flush=True)
sky='Maritime sky • cool fill'
cam='Tide • continuous tour'
hero='Spring dive'
tgt=[aeration.AER,hero,'Approach • hair and beads',sd.SEA,cam,'Pacific • afternoon']
for stamp in args[1:]:
 for prefix in [entry.SHEET,entry.SPRAY]:
  if int(stamp)<=472:tgt.append(prefix+stamp.zfill(4))
starts=['Tanks •','North tank •','North and south •','Plate columns','Hydraulic cement •','Raised walkways','Walkway •','Horticultural crown','Glazing bars','Arched plate','West elevation •','Eastern promenade']
with bpy.data.libraries.load(str(R/'scene'/'TOWER.blend'),link=False) as (a,b):
 assert set(tgt)<=set(a.objects)
 b.objects=list(set(tgt+[o for o in a.objects if o.startswith(tuple(starts))]))
 b.worlds=[sky]
 b.materials=[sd.WET]
for ob in b.objects:s.collection.objects.link(ob)
arm=s.objects[hero].parent
if arm.name not in s.objects:s.collection.objects.link(arm)
for im in bpy.data.images:
 if im.packed_file:
  im.filepath_raw="//Packed/"+Path(im.filepath).name
  for item in im.packed_files:item.filepath=im.filepath
s.world=b.worlds[0];s.camera=s.objects[cam]
say([len(s.objects),len(bpy.data.images),len(s.objects[sd.SEA].data.vertices)])
if args[0]!='original':print('Air revision',aeration.apply(s,args[0]),flush=True)
if args[0]=='pond':
 import paddling
 print('Hand revision',paddling.apply(s),flush=True)
say('combined')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
s.cycles.samples=13;s.cycles.adaptive_min_samples=4;s.cycles.max_bounces=6;s.cycles.transmission_bounces=5
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.328
s.camera.data.dof.use_dof=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.21
s.render.use_border=True;s.render.use_crop_to_border=True
s.render.border_min_x=.005;s.render.border_max_x=.995
s.render.border_min_y=.151;s.render.border_max_y=.823
out=D/'daily'/args[0];out.mkdir(exist_ok=True,parents=True)
for n in args[1:]:
 s.frame_set(int(n));say('testing '+n)
 print('eye',tuple(s.camera.location),flush=True)
 rendering.shot(s,out/(n+'.png'))
 say('photographed '+n)
