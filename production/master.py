"""Assembly for editorial preview, final photography and the portable Blender file."""
from pathlib import Path
import os,sys,bpy,time,json
sys.path.insert(0,os.getcwd())
from build import *
from shotplan import track
from performance import PERF
def optim():
 n=len(bpy.data.objects)
 ofs=0;ids=set()
 for s in arg('company','').split(','):
  if not s:continue
  meta=json.loads((PERF/(s+'.json')).read_text())
  ids.update((p.get('name',''),p.get('key','')) for p in meta['people'])
  ofs+=len(meta['people'])
 static=0;rigs=0
 for o in bpy.data.objects:
  if o.type=='ARMATURE':
   rigs+=1
   if o.name in bpy.context.view_layer.objects:o.hide_set(True)
  if o.type!='MESH':continue
  if o.parent and o.parent.type=='ARMATURE':
   if o.name.startswith(('Grandstand','Perched','Life saver','On the steps • Resting','Sun •','Deck •','Planks •','Lookout •','Club •','The north clock','Along the shallows','In the cane chairs','The promenade')):
    # At this distance the motion within one exposure is below the size of a pixel.
    o.cycles.use_deform_motion=False;static+=1
  if o.name.startswith('Running sheets'):o.cycles.use_deform_motion=False
 seats=len(json.loads((PERF/'seatplan.json').read_text())) if 'tier' in argv else 0
 log(f'Scene {n} objects, {len(bpy.data.meshes)} meshes, {len(bpy.data.images)} images, {rigs} armatures, {ofs}+{seats} people. {static} distant or still.')
 return ofs,seats
def screens():
 # A clear solid camera view for the first time the scene is opened.
 scene.camera.data.passepartout_alpha=.985
 for ws in bpy.data.screens:
  for ar in ws.areas:
   if ar.type=='VIEW_3D':
    for sp in ar.spaces:
     if sp.type!='VIEW_3D':continue
     sp.overlay.show_overlays=False
     sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
     sp.shading.show_cavity=True;sp.shading.cavity_type='SCREEN';sp.shading.curvature_ridge_factor=.765;sp.shading.curvature_valley_factor=.793
     sp.clip_end=1500.;sp.clip_start=.045
     rv3=sp.region_3d
     rv3.view_distance=33;rv3.view_location=(21,38.,4.)
     rv3.view_perspective='CAMERA';rv3.view_camera_zoom=10.2
   elif ar.type=='OUTLINER':
    for sp in ar.spaces:
     if sp.type=='OUTLINER':
      sp.show_restrict_column_render=True;sp.show_restrict_column_viewport=True
 for o in bpy.context.selected_objects:o.select_set(False)
 bpy.context.view_layer.objects.active=scene.camera
def setup_film():
 sc=scene;r=sc.render;c=sc.cycles
 r.resolution_x=3840;r.resolution_y=2160
 r.fps=24;r.fps_base=1.
 sc.frame_start=1;sc.frame_end=1440;sc.frame_step=1
 r.image_settings.file_format='OPEN_EXR';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.image_settings.exr_codec='PIZ'
 r.use_motion_blur=True;r.motion_blur_position='CENTER';r.motion_blur_shutter=float(arg('shutter','.296'))
 r.filepath='//Frames/Sutro_'
 r.use_file_extension=True;r.use_overwrite=True
 c.samples=int(arg('s','128'))
 c.adaptive_threshold=float(arg('ad','.023'));c.adaptive_min_samples=int(arg('lo','16'))
 c.filter_width=1.358
 c.use_animated_seed=False
 c.use_preview_denoising=True;c.preview_samples=20
 sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
 sc.sync_mode='FRAME_DROP'
 sc.frame_set(1)
def placard(count):
 a,b=count
 scene['Sutro Baths']='San Francisco | A reconstruction set around 1900'
 scene['Film']='24 fps  •  1–1440  •  3840 × 2160'
 scene['Players']=a+b
 scene['Saltwater']='All fluid meshes and wave fields are included. No simulation bake required.'
 scene['Sound and finishing']='The released film has a separate stereo mix, a color grade and optical finishing.'
 text=bpy.data.texts.new('READ ME  •  Sutro Baths')
 text.write(f"""SUTRO BATHS     /     SAN FRANCISCO, ca. 1900
A continuous tour in 60 seconds

Open the camera view with Numpad 0. The timeline markers locate the main
stops along a single moving camera. Set the viewport to Rendered for water,
glazing, light and haze. In solid shading the water will appear opaque.

The scene is in metres. A single 163-metre path crosses the pool hall.
Frame 1 is the first exposure. Frame 1440 closes
the minute. The native frame size is 3840 x 2160 at 24 fps. The lighting
and volume transport rely on Cycles. The scene was built in Blender 4.5 LTS
for a high-memory GPU. Use CPU rendering if needed. Set resolution to 25%
and reduce Cycles samples to 8 or 16 for quick studies.

The water simulations are baked into the scene. The saltwater
surface combines shape keys and Geometry Nodes. The swept surfaces around
the entries are time-switched meshes, with subframe velocity for shutter
blur. Each motion study is independent. Edit the timing with care so a
performer, apparatus and water contact remain in step.

{a} patrons have individual actions. The {b} upper stand spectators
share 60 animated collections. Enable overlays to reveal the selection
outlines and unhide the armatures in the outliner to change a performance.

Render output is a numbered half-float OpenEXR sequence in a Frames folder
next to this project. Render a single frame with F12. The delivered MP4
adds a finishing pass and stereo soundtrack outside Blender.

To explore a few different lighting and performance cues, try these frames.

   52     Across the L-shaped plunge
  411     Springboard and first diver
  429     Entry and splash
  461     Underwater with the swimmer
  486     Refraction through the surface
  555     Return to air
  595     Flying rings
  731     North slide
  826     High dive
  965     The clock gallery
 1135     Warm tank
 1435     The trusses and grandstand

The camera, architecture, animated performances and costume designs were
created for this reconstruction.
The reconstruction is interpretive. See the companion notes for archival
evidence, modelling choices and source credits. The human base meshes,
morphs, skin and hair resources come from MakeHuman's CC0 assets. Wood,
plaster, metal, stone and sky textures come from Poly Haven. No external
script, simulation folder or network fetch is required to load the scene.
""")
def pack():
 for im in bpy.data.images:
  if im.source=='FILE' and not im.packed_file:
   p=Path(bpy.path.abspath(im.filepath))
   if not p.is_file():raise FileNotFoundError(str(p))
 bpy.ops.file.pack_all()
 missing=[(i.name,i.filepath) for i in bpy.data.images if i.source=='FILE' and not i.packed_file and i.users>0]
 if missing:raise RuntimeError(missing)
 loaded=[i for i in bpy.data.images if i.packed_file]
 log(f'Packed {len(loaded)} raster assets, {sum(i.packed_file.size for i in loaded)/1.e6:.2f} MB')
 # Use virtual paths for the packed files so unpacking is self-contained.
 seen=set()
 for i,im in enumerate(sorted(loaded,key=lambda ob:ob.name)):
  src=Path(im.filepath)
  key='%03d-%s'%(i+1,src.name)
  path='//Packed/'+key
  assert path not in seen;seen.add(path)
  for pf in im.packed_files:pf.filepath=path
  im.filepath_raw=path
def write(folder):
 bpy.context.preferences.filepaths.save_version=0
 scene.render.filepath='//Frames/Sutro_'
 log('Saving '+str(folder))
 bpy.ops.wm.save_as_mainfile(filepath=str(folder),relative_remap=False,compress=True)
 log('Saved '+str(folder)+'  %.2f MB'%(folder.stat().st_size/1.e6))
if __name__=='__main__':
 build();track()
 from optical_tests import optimise
 optimise(scene,argv)

 setup_film();count=optim();placard(count)
 screens();pack()
 write(ROOT/'scene'/arg('dst','STUDY.blend'))
