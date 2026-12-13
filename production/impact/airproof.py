from pathlib import Path
import sys,numpy as np,os,bpy,resource
from mathutils import Vector as V
R=Path.cwd();D=R/'impact';sys.path[:0]=[str(R),str(D)]
import rendering,cling,spindrift as sd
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
tgt=[hero,'Approach • hair and beads',sd.SEA,cam,'Pacific • afternoon']
starts=['Sheet • dive   ','Drops and bubbles • dive   ','Tanks •','North tank •','North and south •','Plate columns','Tension network','Hydraulic cement •','Handrails and access','Raised walkways','Walkway •','Horticultural crown','Glazing bars','Arched plate','West elevation •','Eastern promenade']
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
print('Old drops and sheets',entry.verify(s,'pearl'),flush=True)
print('Original visibility',s.objects[entry.SPRAY+'0424'].visible_transmission,flush=True)
if args[0]!='original':
 print('Bubbles',cling.apply(s),flush=True)
 print('Resampled',entry.verify(s,'ribbon'),flush=True)
say('combined')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
s.cycles.samples=14;s.cycles.adaptive_min_samples=4;s.cycles.max_bounces=6;s.cycles.transmission_bounces=5
s.render.resolution_x=2048;s.render.resolution_y=1152;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.328
s.camera.data.dof.use_dof=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.21
s.render.use_border=True;s.render.use_crop_to_border=True
s.render.border_min_x=.277;s.render.border_max_x=.704
s.render.border_min_y=.273;s.render.border_max_y=.684
out=D/'daily'/args[0];out.mkdir(exist_ok=True,parents=True)
for n in args[1:]:
 s.frame_set(int(n));say('testing '+n)
 print('eye',tuple(s.camera.location),flush=True)
 rendering.shot(s,out/(n+'.png'))
 say('photographed '+n)
