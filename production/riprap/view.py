from pathlib import Path
import sys,bpy,numpy as np
here=Path.cwd();sys.path[:0]=[str(here/'windows'),str(here)]
import shingle
sc=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
label,flag,size,n,*fs=args
if flag!='before':
 path=Path('riprap')/(flag+'.npz')
 shingle.LOCATION=path
 print('Setting',shingle.apply(sc),flush=True)
for obj in sc.objects:
 if obj.type=="MESH" and obj.name!=shingle.sw.FIELD and not obj.name.startswith(("Across the crown","Cloud shadow")):obj.hide_render=True
sc.render.use_simplify=True;sc.cycles.texture_limit_render="1024"
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(n);sc.cycles.use_denoising=True;sc.cycles.denoising_use_gpu=False;sc.cycles.max_bounces=2
sc.render.use_motion_blur=False;sc.render.resolution_percentage=int(size)
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.50;sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
sc.render.use_border=True;sc.render.use_crop_to_border=True
sc.camera.data.dof.use_dof=False
for t in fs:
 sc.frame_set(int(t))
 x,y={121:(1820,1500),103:(1770,1460),159:(1960,1650),174:(2130,1778),86:(1742,1444)}[int(t)]
 left,top,width,height=x-375,y-189,750,433
 sc.render.border_min_x=left/3840;sc.render.border_max_x=(left+width)/3840
 sc.render.border_min_y=1-(top+height)/2160;sc.render.border_max_y=1-top/2160
 sc.render.filepath=str(here/'riprap'/(label+t+'.png'))
 bpy.ops.render.render(write_still=True)
