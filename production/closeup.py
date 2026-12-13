import bpy,sys,time,json,os
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:]
def param(key,default):
 return args[args.index(key)+1] if key in args else default
version=param('version','A')
source=param('src','Sutro-Baths.blend')
bpy.ops.wm.open_mainfile(filepath=str(root/'scene'/source),load_ui=False,use_scripts=False)
import rendering,bathfinish
sc=bpy.context.scene;r=sc.render
print('Body',bathfinish.choose(),flush=True)
print('Added',bathfinish.improve(version),flush=True)
if version in ("D","E"):bathfinish.pullfocus(sc)
rendering.gpu()
n=int(param('samples',144));th=float(param('ad',.021))
outdir=root/'frames'/'screen-tests'/version
outdir.mkdir(parents=True,exist_ok=True)
ms=[
 (556,1860,1000,3180,1770,.0183),
 (559,1884,1056,3220,1800,.328),
 (563,1930,1162,3500,2070,.328),
 (549,1710,938,3180,1760,.328),
 (568,2200,1400,3839,2159,.328),
 (556,1860,1000,3180,1770,.328),
 (556,2260,1190,2650,1520,.004)]
for ix in map(int,param('ids','0,1').split(',')):
 frame,x1,y1,x2,y2,shut=ms[ix]
 if version in ("D","E"):
  x1-=92;x2-=92;y1-=115;y2-=115
 sc.frame_set(frame)
 assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(3840,2160,100)
 r.use_border=True;r.use_crop_to_border=True
 r.border_min_x=(x1+.0625)/3840;r.border_max_x=(x2+.0625)/3840
 r.border_min_y=1-(y2-.0625)/2160;r.border_max_y=1-(y1-.0625)/2160
 r.motion_blur_shutter=shut
 sc.cycles.samples=n;sc.cycles.adaptive_threshold=th;sc.cycles.adaptive_min_samples=22
 name='%04d-%d'%(frame,ix)
 dest=outdir/(name+'.exr')
 if dest.exists() and 'overwrite' not in args:continue
 print('Examining',version,name,frame,x1,y1,x2,y2,shut,flush=True)
 t=time.perf_counter()
 rendering.shot(sc,str(dest))
 print('Reference',dest.name,round(time.perf_counter()-t,1),flush=True)
 jpeg=dest.with_suffix('.jpg')
 r.image_settings.file_format='JPEG';r.image_settings.quality=99
 bpy.data.images['Render Result'].save_render(str(jpeg),scene=sc)
 r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';r.image_settings.exr_codec='PIZ'
 dest.with_suffix('.json').write_text(json.dumps(dict(frame=frame,x1=x1,y1=y1,x2=x2,y2=y2,n=n)))
