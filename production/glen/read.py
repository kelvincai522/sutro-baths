from pathlib import Path
import sys,bpy,numpy as np
here=Path.cwd();sys.path[:0]=[str(here/'windows'),str(here)]
import shingle
sc=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
label,flag,size,n,*fs=args
shingle.apply(sc)
if flag!='before':
 import foreland
 print('Installation',foreland.apply(sc,flag),flush=True)
sc.render.use_simplify=True;sc.cycles.texture_limit_render="1024"
for image in bpy.data.images:
 if image.source=="FILE" and max(image.size)>1640:
  width,height=image.size;ratio=1016/max(width,height);image.scale(int(width*ratio),int(height*ratio));image.update()
for ob in sc.objects:
 if ob.type!='MESH':continue
 if 'Stone' in ob.data.attributes:
  data=shingle.sw.pack._field(ob.data)
  x,y,z=data[0].T
  show=(y>61)&(y<190)&(x>-83)&(x<60)
  if show.sum():shingle.sw.pack._write(ob.data,[entry[show] for entry in data])
  else:ob.hide_render=True
sc.cycles.use_light_tree=False
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(n);sc.cycles.use_denoising=True;sc.cycles.denoising_use_gpu=False;sc.cycles.max_bounces=2
sc.render.use_motion_blur=False;sc.render.resolution_percentage=int(size)
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.913;sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
sc.render.use_border=True;sc.render.use_crop_to_border=True
sc.camera.data.dof.use_dof=False
for t in fs:
 sc.frame_set(int(t))
 left,top,width,height={279:(0,375,1650,654),259:(143,394,1595,621),194:(510,448,1450,544),121:(820,504,1010,355)}[int(t)]
 sc.render.border_min_x=left/3840;sc.render.border_max_x=(left+width)/3840
 sc.render.border_min_y=1-(top+height)/2160;sc.render.border_max_y=1-top/2160
 sc.render.filepath=str(here/'glen'/(label+t+'.png'))
 bpy.ops.render.render(write_still=True)
