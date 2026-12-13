"""Native Cycles tests for the separate exterior movement."""
import bpy,sys,os
from pathlib import Path
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
def get(k,d):return args[args.index(k)+1] if k in args else d
sys.path[:0]=[str(root/'windows'), str(root)]
bpy.ops.wm.read_factory_settings(use_empty=True)
from strath import *
sc=scene
name=get('name','Cove')
folder=root/'previews'/'shore'/name
folder.mkdir(exist_ok=True,parents=True)
cam=configure();sun(get('sky','kloppenheim_06_puresky'),float(get('spin',0)),float(get('skyval',1.)))
rocks()
if 'bare' not in args:armouring()
flag()
if "cliffs" in args:stacks()
if 'whole' in args:
 import breccia
 print('Repaired the scans',breccia.apply(sc),flush=True)
cam.data.dof.aperture_fstop=float(get('stops',6.73))
sc.cycles.filter_width=float(get('aperture',1.293))
sc.render.motion_blur_shutter=float(get('duration',.247))

if 'ground' not in args:
 if 'hall' in args:
  import drydock
  drydock.house()
  if "yard" in args:
   import waterside
   waterside.build()
 else:testhouse()
if "shoal" in args:
 import harbour as boil
 sea=boil.surface()
else:testwater()
if "drops" in args:
 import frothcloud as ff
 drift=ff.model(float(get("mist",.525)),float(get("drop",.795)))
if "air" in args:
 import airlight
 airlight.key(float(get("cover",.429)),float(get("haze",.000733)),float(get("sun",1.)))
if "steam" in args:
 import chimney
 chimney.build(float(get("charge",1.)))
if "wings" in args:
 import westers
 westers.build()
if "baked" in args:
 from flipbook import motion
 motion(sea[0],drift)
sc.frame_set(1)
sc.render.resolution_x=int(get('w',1280));sc.render.resolution_y=round(sc.render.resolution_x*9/16)
sc.cycles.samples=int(get('s',26))
sc.cycles.adaptive_threshold=float(get('ad',.051));sc.cycles.adaptive_min_samples=min(int(get('lo',7)),sc.cycles.samples-1)
sc.view_settings.exposure=float(get('ev',-.913))
sc.render.use_motion_blur='motion' in args
for f in map(int,get('fr','1,159,287').split(',')):
 if 'skies' in args and f<=4:
  env=next(n for n in sc.world.node_tree.nodes if n.type=='TEX_ENVIRONMENT')
  sky=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
  direction=next(n for n in sc.world.node_tree.nodes if n.type=='VECTOR_ROTATE')
  probe=['kloppenheim_06_puresky','kloofendal_48d_partly_cloudy_puresky','evening_road_01_puresky','kloofendal_38d_partly_cloudy_puresky'][f-1]
  info=json.loads((HERE/'ground/lights.json').read_text())[probe]
  env.image=imagefile(SOURCE/(probe+'.hdr'))
  sky.inputs[1].default_value=4.285/info['above']
  direction.inputs['Rotation'].default_value[2]=rad(-info['bearing'])-atan2(AXIS.y,AXIS.x)
  sc.frame_set(1)
 else:sc.frame_set(f)
 if 'siding' in args:
  cam.animation_data_clear();cam.data.animation_data_clear()
  cam.location=V((-28.2,-34.31,10.722))
  cam.rotation_quaternion=(V((-6.722,-4.2,11.877))-cam.location).to_track_quat('-Z','Y')
  cam.data.lens=43.74;cam.data.dof.focus_distance=37.4
 if "shoal" in args and "baked" not in args:boil.update(sea,f)
 if "drops" in args and "baked" not in args:ff.update(drift,f)
 p=folder/f'{f:04d}'
 sc.render.image_settings.file_format='OPEN_EXR'
 sc.render.image_settings.color_depth='16'
 sc.render.image_settings.exr_codec='PIZ'
 shot(sc,p.with_suffix('.exr'))
 sc.render.image_settings.file_format='JPEG'
 sc.render.image_settings.quality=98
 bpy.data.images['Render Result'].save_render(str(p.with_suffix('.jpg')),scene=sc)
 log(f'Coast {name} {f}')
