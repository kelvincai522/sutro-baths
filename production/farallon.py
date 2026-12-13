"""Build or independently open and audit an entirely packed projection of the western shore."""
import bpy,numpy as np,sys,math,json,os
from hashlib import sha256
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root/'windows'),str(root)]
args=sys.argv[sys.argv.index('--')+1:]
def arg(k,d):return args[args.index(k)+1] if k in args else d
check='check' in args
dst=root/'scene'/arg('file','FARALLON.blend')
snd=root/'sound'/'surf'/'prints'
if check:
 bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=True,use_scripts=False)
else:
 bpy.ops.wm.open_mainfile(filepath=str(root/'scene'/'SHINGLE.blend'),load_ui=True,use_scripts=False)
from airtrack import *
import shingle,foreland,spume
import shopfront,timberend,pierfoot,sluice,harbour as boil,frothcloud,airlight,chimney,westwind,flipbook,breccia,windglass,clearstrand,runoff
import mouthglass,pipework,crosswash,stonewall,sidecut,stackyard,railhand
sc=bpy.context.scene
tracks=[('Across the strait','Sea and air','COLOR_05'),('Breakers','Breakers','COLOR_04'),('Western gulls','Western gulls','COLOR_03')]
marks=[(1,'Cliff House'),(69,'Flag Rock'),(125,'The crossing'),(171,'The bluff'),(227,'The west wall'),(265,'White water')]
field=HERE/'ground'/'reef'/'book'
atlas=json.loads((field/'full.json').read_text())
files={e['file']:e for q in atlas.values() for e in q}
def sounds():
 # Use a temporary relative root at the actual destination, so even
 # unpacking does not depend on the production system.
 ed=sc.sequence_editor_create()
 for idx,(k,title,label) in enumerate(tracks,1):
  a=snd/(k+'.wav')
  st=ed.strips.new_sound(title,str(a),channel=idx,frame_start=1)
  st.select=False;st.show_waveform=True;st.volume=1.;st.pan=0.
  st.color_tag=label
  ed.channels[idx].name=title
  so=st.sound;so.name=title;so.pack()
  assert so.packed_file and so.packed_file.size==a.stat().st_size
  so.filepath='//Packed/'+a.name
  assert st.frame_final_start==1 and st.frame_final_end==289
 sc.render.use_sequencer=False
 sc.audio_volume=1.
def pack():
 imgs=[x for x in bpy.data.images if x.source=='FILE' and x.users>0]
 seen=set()
 for j,q in enumerate(sorted(imgs,key=lambda a:a.name)):
  tag=Path(q.filepath).name
  if not q.packed_file:
   p=Path(bpy.path.abspath(q.filepath))
   assert p.is_file(),(q.name,q.filepath,p)
   q.pack()
  assert q.packed_file and q.packed_file.size
  if tag in files:
   assert q.packed_file.size==files[tag]['size']
   key=tag
  else:key='%03d-'%(j+1)+tag
  path='//Packed/'+key
  assert path not in seen;seen.add(path)
  for pf in q.packed_files:pf.filepath=path
  q.filepath_raw=path
 assert {Path(k).name for k in seen}>=set(files)
 log('Packed %d rasters and fields, %0.1f MB'%(len(imgs),sum(i.packed_file.size for i in imgs)/1e6))
def notes():
 f=bpy.data.texts.new('READ ME  •  Off Point Lobos')
 f.write("""SUTRO BATHS    /    THE WESTERN SHORE
San Francisco, around 1900    •    12 seconds    •    24 fps

Fly north from a view near the Cliff House and cross the old barrier
by Flag Rock. The tracks on the rubble seawall bend out into the cove.
Behind the western sash, the iron spans and slide structures follow
the interior reconstruction. The separate film through the hall runs
a full minute.

CAMERA AND LIGHT

The scene opens at frame 1. Render the active camera with Cycles.
Exposures are in scene-linear RGB. The delivery print also has a
separate optical and colour pass, added after rendering. The three
synchronized sounds in the Video Sequencer can be heard or muted
individually. They are kept clear of the camera render.

The camera has a small inertial response to gusts coming in
off the ocean. All its transforms and optical changes are baked.
The five western gulls move independently. Select one in the Outliner
to find the wing and body shapes, including recovery at the wrists,
folding at the elbows and local changes of feather angle.

SURF

Select Pacific • from sea cave to horizon. Its first modifier reads
the water height, entrained air and intensity from a pair of packed
OpenEXR fields. Spindrift • white water overtopping the sill uses a
second pair of fields to lift and scatter the spray. The sea updates
at shutter subframes through Geometry Nodes.

Two more fields supply detail at the surface. The shorter waves on
the water move at speeds set by gravity and surface tension. Wind-slope
holds their gradients, across two different spans of ocean. Spume
follows the current under each crest to track the small bubbles as
they recede, disperse and mix with the next wave.

Look for The last wave • pocket strand along the foreshore. Two
Shingle fields animate the rush of water over the gravel and carry
the foam back towards the sea. Each cell in this area spans about
six centimetres. At the toe of an advancing breaker the faster
surface layer spreads ahead, wetting sand between individual stones.

Backwash • water draining off the revetment reads
the ninth field, Runback. This records when a breaker hits the wall,
where spray lifts off and where water lingers on the rocks. Leave
the numerical maps on Non-Color with Channel Packed alpha.

By Flag Rock the water divides around the stones at the base of the
wall. The local grid has 22 steps per frame. Six packed fields carry
the water level and foam, wetting and separate, wind-driven droplets.
The first nine maps and these six local maps are stored in the file.

LOOK ALONG THE WEST WALL

The sash is divided into 1,650 individual lights. The sheet glass
takes both its faces into account as the camera moves past it. At the
foot of the wall, 931 additional stones stand in the swash near the
yard, and another 902 line the edge below the tracks. Water drains
back through the fractures, darkening the stone until it dries.

On the crest of the breakwater, look for a dark line on posts.
This detail follows a view from the Cliff House around 1901.
The timber, supports and joints are interpretations. The photo
does not specify its purpose. The source is OpenSFHistory,
photograph wnp70.0410 from the Marilyn Blaisdell Collection.

The depth and length scale of a breaking set follow a shallow-water
model with a band of dispersive waves. The simulation is baked here.
Stone and sand occupy real height above the same vertical datum as
the mesh. Positions are in metres relative to easting 542800 and
northing 4181500 in UTM zone 10N. The working water height of 1.03 m
NAVD88 is an artistic choice for this afternoon.

HOW MUCH IS KNOWN

The profile, vents, boarded windows and curve of the tramway are
estimates based on period views from the south. The Coast Survey
chart no. 5532, the USGS San Francisco B23 survey and the NOAA
coastal elevation model give context for the rocks. Their outlines,
colours, waves, weather and the activity in the yard are interpreted.
The worker at the tramway is an imagined figure.
The light and dark piles near the works are visible in the view
numbered wnp4.0031b. The contents of the heaps and arrangement
of the stock are estimates. The OpenSFHistory negatives wnp71.0441 and wnp71.0902 from around
1910 and 1912 show the shelter above the intake and a timber stair
doubling back across the bluff above the tracks. The treads, railing,
pier supports and masonry are my interpretation. Those views postdate
the years suggested by the clothing and architecture of the baths.
There is no claim to a particular tide or date.

CREDITS

U.S. Geological Survey, NOAA National Centers for Environmental
Information, National Park Service and the Western Neighborhoods
Project. Find the photographs and reports in the companion guide.
Rock scans, foliage, texture maps and panoramic sky from Poly Haven
(CC0). The gull calls were recorded in Golden Gate National Recreation
Area and the ocean in Olympic National Park. Field recordings from
the National Park Service Sound Gallery. Additional waves from
jasinski, Alki Beach, selected by qubodup (CC0). Each sound follows
the moving camera. This is a newly composed scene.
""")
 for f,label in marks:sc.timeline_markers.new(label,frame=f)
 sc['Movement']='Cliff House to the west windows. A companion to the sixty-second film through the hall.'
 sc['Reconstruction']='Ca. 1900, interpreted using historical photographs and later terrain measurements.'
 sc['Data']='All texture maps, the sky, sound and water fields are packed.'
def build():
 cam=configure()
 cam.data.dof.aperture_fstop=6.73
 sc.cycles.filter_width=1.293
 sc.render.motion_blur_shutter=.247
 sun('kloppenheim_06_puresky',0.,1.)
 rocks();armouring();flag();stacks()
 breccia.apply(sc)
 shopfront.house()
 timberend.build()
 pierfoot.apply(sc)
 sea=boil.surface()
 drift=frothcloud.model(.525,.795)
 airlight.key(.526,.000936,1.07)
 chimney.build(1.72)
 westwind.build()
 flipbook.motion(sea[0],drift)
 clearstrand.apply(sc)
 runoff.apply(sc)
 print('Adding mouthglass',mouthglass.apply(sc),flush=True)
 print('Adding pipework',pipework.apply(sc),flush=True)
 print('Adding crosswash',crosswash.install(sc),flush=True)
 print('Adding stonewall',stonewall.apply(sc),flush=True)
 print('Adding sidecut',sidecut.apply(sc),flush=True)
 print('Adding stackyard',stackyard.apply(sc),flush=True)
 print('Adding railhand',railhand.apply(sc),flush=True)
 sc.frame_set(1)
 sc.render.filepath='//Frames/Shore_'
 sc.render.fps=24;sc.render.fps_base=1.;sc.frame_step=1
 sc.render.use_file_extension=True
 sc.view_settings.exposure=-.913
 sc.render.use_persistent_data=True
 sc.render.motion_blur_position='CENTER'
 sc.cycles.use_animated_seed=False
 sc.cycles.use_preview_denoising=True
 sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
 sc.sync_mode='FRAME_DROP'
 sc.render.image_settings.file_format='OPEN_EXR'
 sc.render.image_settings.color_depth='16'
 sc.render.image_settings.color_mode='RGB'
 sc.render.image_settings.exr_codec='PIZ'
 notes()
 screens()
 sounds()
 for bank in list(bpy.data.libraries):
  log('Remembered sources %s • %d references'%(bank.name,len(bank.users_id)))
  assert not bank.users_id,(bank.name,list(bank.users_id)[:4])
  bpy.data.libraries.remove(bank)
 pack()
 bpy.context.view_layer.update()
def verify():
 assert 1==sc.frame_start and 288==sc.frame_end and 24==sc.render.fps and sc.render.fps_base==1.
 assert len(bpy.data.scenes)==1 and not bpy.data.libraries,(list(bpy.data.scenes),list(bpy.data.libraries))
 assert sc.render.engine=='CYCLES' and (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(3840,2160,100)
 assert sc.render.use_motion_blur and sc.camera and not sc.render.use_sequencer
 assert len(sc.timeline_markers)==len(marks)
 gulls=[o for o in sc.objects if o.name.startswith('Western gull • ')]
 assert len(gulls)==5
 for o in gulls:
  assert o.rotation_mode=='YXZ' and o.cycles.use_deform_motion
  assert len(o.data.shape_keys.key_blocks)>20
  assert o.data.shape_keys.animation_data.action and o.animation_data.action
  assert abs(o.scale.x-o.scale.y)<1.e-6 and abs(o.scale.z-o.scale.y)<1.e-6
  assert not o.animation_data.drivers
 for t in bpy.data.materials:
  if t.use_nodes:assert all(l.is_valid for l in t.node_tree.links),t.name
 assert len(sc.sequence_editor.strips)==len(tracks)==len(bpy.data.sounds)
 assert len(bpy.data.texts)>=1
 for st in sc.sequence_editor.strips:
  assert (st.frame_final_start,st.frame_final_end,st.mute,st.volume)==(1,289,False,1.)
  so=st.sound
  a=snd/Path(so.filepath).name
  assert so.packed_file.size==a.stat().st_size and sha256(so.packed_file.data).digest()==sha256(a.read_bytes()).digest()
  assert so.filepath.startswith('//Packed/')
 live=[q for q in bpy.data.images if q.users and q.source=='FILE']
 assert all(q.packed_file and q.filepath.startswith('//Packed/') for q in live)
 assert all(q.source not in ('MOVIE','SEQUENCE','TILED') for q in bpy.data.images)
 book={Path(q.filepath).name:q for q in live if Path(q.filepath).name in files}
 assert len(book)==len(files)==4
 windglass.check()
 clearstrand.check(sc,True)
 runoff.check(sc)
 print('Check mouthglass',mouthglass.verify(sc),flush=True)
 print('Check pipework',pipework.verify(sc),flush=True)
 print('Check crosswash',crosswash.verify(sc),flush=True)
 print('Check shingle',shingle.verify(sc),flush=True)
 print('Verify headland',foreland.verify(sc),flush=True)
 print('Verify fine surf',spume.verify(sc),flush=True)
 print('Check stonewall',stonewall.verify(sc),flush=True)
 print('Check sidecut',sidecut.verify(sc),flush=True)
 print('Check stackyard',stackyard.verify(sc),flush=True)
 print('Check railhand',railhand.verify(sc),flush=True)
 pierfoot.check(sc)
 sluice.check(sc)
 for k,q in book.items():
  assert q.packed_file.size==files[k]['size']
  assert q.alpha_mode=='CHANNEL_PACKED' and q.colorspace_settings.name=='Non-Color'
  if check:assert sha256(q.packed_file.data).hexdigest()==files[k]['sha256']
 for q in bpy.data.node_groups:
  assert all(l.is_valid for l in q.links),q.name
 sea=sc.objects['Pacific • from sea cave to horizon']
 spray=sc.objects['Spindrift • white water overtopping the sill']
 assert sea.modifiers[0].type==spray.modifiers[0].type=='NODES'
 assert 'Shore datum' in sea.data.attributes
 if check:
  for f in (1,3,32,65,86,98,104,110,119,121,140,144,145,146,147,148,160,190,217,247,251,261,277,287,288):
   sc.frame_set(f)
   clearstrand.compare(sc,f)
   crosswash.compare(sc,f)
   p,q,lens,focus=camera_pose(f)
   delta=(sc.camera.location-p).length
   assert delta<.002 and abs(sc.camera.rotation_quaternion.dot(q))>.9999996
   assert abs(sc.camera.data.lens-lens)<.0005 and abs(sc.camera.data.dof.focus_distance-focus)<.0005
   dg=bpy.context.evaluated_depsgraph_get()
   for gull in gulls:
    ob=gull.evaluated_get(dg)
    assert all(np.isfinite(np.array(ob.location)))
    v=np.empty((len(ob.data.vertices),3),'f')
    ob.data.vertices.foreach_get('co',v.ravel())
    assert np.isfinite(v).all() and .36<np.max(np.ptp(v,axis=0))*gull.scale.x<1.972
   surf=sea.evaluated_get(dg).data
   block=boil.load(f).reshape((-1,4))
   assert len(surf.vertices)==len(block)
   assert 'Shore datum' in surf.attributes and boil.KEY in surf.attributes
   co=np.empty((len(block),3),'f')
   surf.vertices.foreach_get('co',co.ravel())
   assert np.isfinite(co).all() and np.abs(co[:,2]-block[:,0]).max()<.003,(f,float(np.abs(co[:,2]-block[:,0]).max()))
   surf.attributes[boil.KEY].data.foreach_get('vector',co.ravel())
   assert np.abs(co-block[:,1:4]).max()<.003
   log(f'Frame {f}, lens {lens:.2f}, focus {focus:.2f}, XYZ error {delta:.5f}')
  sc.frame_set(1)
 if check and 'mixdown' in args:
  file=snd/'blender-test.wav'
  result=bpy.ops.sound.mixdown(filepath=str(file),check_existing=False,accuracy=128,container='WAV',codec='PCM',format='S24',channels='STEREO',mixrate=48000)
  assert result=={'FINISHED'}
 log(f'Coast verified. {len(sc.objects)} objects, {len(live)} rasters, 15 packed simulation files and {len(bpy.data.sounds)} sounds.')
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
     sp.clip_end=62900.;sp.clip_start=.045
     rv3=sp.region_3d
     rv3.view_distance=77;rv3.view_location=(-12.,19.,8.)
     rv3.view_perspective='CAMERA';rv3.view_camera_zoom=10.2
   elif ar.type=='OUTLINER':
    for sp in ar.spaces:
     if sp.type=='OUTLINER':
      sp.show_restrict_column_render=True;sp.show_restrict_column_viewport=True
 for o in bpy.context.selected_objects:o.select_set(False)
 bpy.context.view_layer.objects.active=scene.camera

if not check:
 print('Set upper bank',foreland.apply(sc),flush=True)
 print('Set spray',spume.apply(sc),flush=True)
 doc=next(a for a in bpy.data.texts if 'Off Point Lobos' in a.name)
 doc.cursor_set(len(doc.lines)-1,character=len(doc.lines[-1].body))
 doc.write("""
THE UPPER BANK AND THE SURF

The rock face carries shorter bands of sandstone and shale. The survey
sets the outline, while the individual ledges and talus are inferred.
The 2018 field guide by Medley and Waeber describes the headland at
Stop 6. Look beyond the tramway at frame 279. The finer spray at the
seawall follows the timing of the original breaking waves.
""")
 sc.frame_set(1)
 bpy.context.view_layer.update()
verify()
if not check:
 bpy.context.preferences.filepaths.save_version=0
 assert not dst.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
 log('Saved '+dst.name)
