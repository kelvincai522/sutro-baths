"""Compare full-resolution sections rendered on the moving film camera. No reframing."""
import bpy,sys,time,json,os,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:]
def param(key,default):
 return args[args.index(key)+1] if key in args else default
version=param('version','Nickel')
source=param('src','TIDE.blend')
bpy.ops.wm.open_mainfile(filepath=str(root/'scene'/source),load_ui=False,use_scripts=False)
import rendering
sc=bpy.context.scene;r=sc.render
if 'silver' in args:
 import clockstyle
 added=clockstyle.adorn(sc)
 print('Added',len(added),'clock-gallery details',flush=True)
if "spray" in args:
 from sprayfinish import renew
 renew(sc)
if 'outfit' in args:
 from outfitting import put_on
 print('Dressed',put_on(sc),flush=True)
if "west" in args:
 import tideworks
 print("Headland",len(tideworks.tidecoast()),flush=True)
if "fly" in args:
 import wing
 print("In flight",len(wing.assemble()),flush=True)
if "wet" in args:
 import wetwool
 print("Dressing",len(wetwool.apply(sc)),flush=True)
if "acting" in args:
 import wetwool
 wetwool.posture()
if "grip" in args:
 import handles
 handles.grip(sc)
if "split" in args:
 import breakwater
 breakwater.apply(sc)
if "people" in args:
 import reactionpass,looks,humidity
 humidity.apply(sc)
 looks.apply(sc)
 reactionpass.apply(sc)
if "wind" in args:
 import windline
 print(windline.apply(sc),flush=True)
if "shore" in args:
 import westwave
 print(westwave.apply(sc),flush=True)
if "salon" in args:
 import salon
 salon.apply(sc)
if "spritz" in args:
 import spindrift
 print(spindrift.apply(sc),flush=True)
if "upstairs" in args:
 import upstairs
 print(upstairs.apply(sc),flush=True)
if 'hero' in args:
 import hero
 print(hero.apply(sc,(242,54,444,83)))
if 'islands' in args:
 import islanders
 assert len(islanders.apply(sc))==71
if 'bodies' in args:
 import onlookers
 onlookers.apply(sc)
if 'pine' in args:
 import lowerlight
 print('Pine',lowerlight.northwall(sc),flush=True)
if 'cast' in args:
 import faces
 print('Faces',faces.apply(sc),flush=True)
if 'towel' in args:
 import gather
 print('Fresh linen',len(gather.apply(sc)),flush=True)
if 'jet' in args:
 import releasewater
 print(releasewater.apply(sc),flush=True)
if 'play' in args:
 import theatre
 print(theatre.apply(sc),flush=True)
if 'trim' in args:
 import sills
 print(sills.apply(sc),flush=True)
if 'portrait' in args:
 import nosing
 print(nosing.cheeks(sc),flush=True)
if 'drops' in args:
 import flyoff
 flyoff.apply(sc,444)
 flyoff.apply(sc,54)
if 'wakes' in args:
 import trail
 print(trail.apply(sc,beads='beads' in args),flush=True)
if 'copper' in args:
 import copper
 print('Bath rails',copper.apply(sc),flush=True)
if 'coat' in args:
 import topcoat
 print('Gallery',topcoat.apply(sc),flush=True)
if 'wash' in args:
 import slidecoat
 print('Slide',slidecoat.apply(sc),flush=True)
if 'cloth' in args:
 import unfurl
 assert unfurl.apply(sc)==21
if 'late' in args:
 import fitted
 assert fitted.apply(sc,True)==(13,13)
if 'dawn' in args:
 import islanders,hero,fitted
 assert len(islanders.apply(sc))==71
 hero.apply(sc)
 assert fitted.apply(sc,False)==(40,43)
if 'flight' in args:
 import flyoff
 print(flyoff.apply(sc,54),flush=True)
if 'entry' in args:
 import soundings,entry443b as entry443
 print(soundings.apply(sc),flush=True)
 print(entry443.apply(sc),flush=True)
if 'deck' in args:
 import lastwalk
 print(lastwalk.apply(sc),flush=True)
if "breeze" in args:
 import damask
 print(damask.apply(sc),flush=True)
rendering.gpu()
n=int(param('samples',119));th=float(param('ad',.021))
outdir=root/'frames'/'screen-tests'/version
outdir.mkdir(parents=True,exist_ok=True)
ms=[
 (930,44,433,1466,1280,.0183),
 (952,0,507,1544,1243,.0183),
 (902,119,630,1323,1230,.0183),
 (885,0,347,1056,1162,.0183),
 (938,10,581,1386,1288,.328),
 (919,549,616,1727,1248,.328),
 (983,2309,651,3838,1324,.0183),
 (965,0,505,1260,1252,.0183),
 (958,0,478,1320,1245,.328),
 (1001,418,543,1451,1218,.0183)
]
if 'grid' in args:ms=json.loads((root/'geometry'/'close'/param('grid','regions.json')).read_text())
for ix in map(int,param('ids','0,1').split(',')):
 frame,x1,y1,x2,y2,shut=ms[ix]
 assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(3840,2160,100)
 name='%04d-%02d'%(frame,ix)
 dest=outdir/(name+'.exr')
 if dest.exists() and 'overwrite' not in args:continue
 sc.frame_set(frame)
 r.use_border=True;r.use_crop_to_border=True
 r.border_min_x=(x1+.0625)/3840;r.border_max_x=(x2+.0625)/3840
 r.border_min_y=1-(y2-.0625)/2160;r.border_max_y=1-(y1-.0625)/2160
 r.motion_blur_shutter=shut
 sc.cycles.samples=n;sc.cycles.adaptive_threshold=th;sc.cycles.adaptive_min_samples=min(21,n-1)
 print('Examining',version,name,frame,x1,y1,x2,y2,shut,flush=True)
 t=time.perf_counter()
 rendering.shot(sc,str(dest))
 print('Reference',dest.name,round(time.perf_counter()-t,1),flush=True)
 jpeg=dest.with_suffix('.jpg')
 r.image_settings.file_format='JPEG';r.image_settings.quality=100
 bpy.data.images['Render Result'].save_render(str(jpeg),scene=sc)
 r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';r.image_settings.exr_codec='PIZ'
 dest.with_suffix('.json').write_text(json.dumps(dict(frame=frame,x1=x1,y1=y1,x2=x2,y2=y2,n=n,shutter=shut)))
