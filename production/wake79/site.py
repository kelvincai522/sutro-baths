from pathlib import Path
import sys,numpy as np,os,bpy,resource
from mathutils import Vector as V
R=Path.cwd();D=R/'wake79';sys.path[:0]=[str(R),str(D)]
import uncoil,rendering,alongbrass,billow,spindrift as sd
from hydraulics import native
from wake79 import rebound
bpy.ops.wm.read_factory_settings(use_empty=True)
args=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene
s.render.fps=24;s.frame_end=1440
def say(text):
 print('Measure',text,' • current peak MiB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024.,1),flush=True)
sky='Maritime sky • cool fill'
cam='Tide • continuous tour'
tgt=[uncoil.BODY,uncoil.DETAIL,sd.SEA,cam,'Pacific • afternoon',native.NAME,native.BED,native.VEIL,alongbrass.WATER]
starts=['Sheet • north   ','Drops and bubbles • north   ','Brass lined beds','Seven toboggans','Tanks •','North tank •','North and south •','Plate columns','Tension network','Hydraulic cement •','Handrails and access','Raised walkways','Walkway •','Horticultural crown','Glazing bars','Arched plate','West elevation •','Running water • seven','Eastern promenade']
with bpy.data.libraries.load(str(R/'scene'/'TOWER.blend'),link=False) as (a,b):
 assert set(tgt)<=set(a.objects)
 b.objects=list(set(tgt+[o for o in a.objects if o.startswith(tuple(starts))]))
 b.worlds=[sky]
 b.materials=[sd.WET]
for ob in b.objects:s.collection.objects.link(ob)
arm=s.objects[uncoil.BODY].parent
if arm.name not in s.objects:s.collection.objects.link(arm)
for im in bpy.data.images:
 if im.packed_file:
  im.filepath_raw="//Packed/"+Path(im.filepath).name
  for item in im.packed_files:item.filepath=im.filepath
s.world=b.worlds[0];s.camera=s.objects[cam]
say([len(s.objects),len(bpy.data.images),len(s.objects[sd.SEA].data.vertices)])
if args[0]!='original':
 print('Turn',uncoil.apply(s),flush=True)
 print('Discharge',billow.apply(s,R/'hydraulics'/'cache'/'flap'/'packed'),flush=True)
 print('Landing',rebound.apply(s,args[0]),flush=True)
 print('Checked',uncoil.verify(s),rebound.verify(s,args[0]),flush=True)
say('combined')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
s.cycles.samples=10;s.cycles.adaptive_min_samples=4;s.cycles.max_bounces=6;s.cycles.transmission_bounces=5
s.render.resolution_x=2048;s.render.resolution_y=1152;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.use_motion_blur=False
s.camera.data.dof.use_dof=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.21
s.render.use_border=True;s.render.use_crop_to_border=True
s.render.border_min_x=.31;s.render.border_max_x=.69
s.render.border_min_y=.094;s.render.border_max_y=.632
out=D/'daily'/args[0];out.mkdir(exist_ok=True,parents=True)
for n in args[1:]:
 s.frame_set(int(n));say('testing '+n)
 print('eye',tuple(s.camera.location),flush=True)
 rendering.shot(s,out/(n+'.png'))
 say('photographed '+n)
