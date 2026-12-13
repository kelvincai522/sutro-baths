from pathlib import Path
import sys,os,bpy
sys.path.insert(0,os.getcwd())
from build import *
from shotplan import track
build();track()
sc=scene
if "single" in argv:
 from optical_tests import optimise
 optimise(sc,argv)
sc.render.use_motion_blur='blur' in argv
sc.render.motion_blur_shutter=float(arg('shutter',.447))
sc.cycles.samples=int(arg('s',12))
sc.render.resolution_x=int(arg('w',736));sc.render.resolution_y=round(sc.render.resolution_x*9/16)
sc.render.image_settings.file_format='JPEG' if 'png' not in argv else 'PNG';sc.render.image_settings.quality=97
folder=PRE/arg('name','tour');folder.mkdir(exist_ok=True)
if 'save' in argv:bpy.ops.wm.save_as_mainfile(filepath=str(folder/'bath.blend'),compress=False)
def frames():
 if 'fr' in argv:return [int(x) for x in arg('fr','1').split(',')]
 if 'sec' in argv:return [int(1+float(x)*24) for x in arg('sec','1').split(',')]
 return range(int(arg('start',1)),int(arg('end',1440))+1,int(arg('step',48)))
for f in frames():
 sc.frame_set(f)
 shot(sc,str(folder/('%04d'%f)))
