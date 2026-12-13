"""Prepare an editorial copy with self-contained two-track mix and four reference cameras."""
import bpy,sys,math,os,json
from pathlib import Path
from mathutils import Quaternion
from math import radians as rad
from hashlib import sha256
root=Path(__file__).resolve().parent
sounddir=root/'sound'/'tracks'/'edit'
src=root/'scene'/'Sutro-Baths.blend'
study=[
 ('N42','The main deck','D. H. Wulzen, April 8, 1900. GOGA 18480.'),
 ('N41','The iron columns','D. H. Wulzen, April 8, 1900. GOGA 18480.105.'),
 ('N53','The clock gallery','Interpretation Negative Collection. GOGA 2316.'),
 ('N35','The south slide','W. C. Billington collection, c. 1896–1907. GOGA 13780.047.')]
def addstudies(film):
 archive={e['no']:e for e in json.loads((root/'research'/'list.json').read_text())}
 cameras={e['key']:e for e in json.loads((root/'guide'/'presscam.json').read_text())}
 for j,(code,name,credit) in enumerate(study,1):
  sc=film.copy()
  sc.name='View %02d  •  %s'%(j,name)
  sc.use_fake_user=True
  sc.timeline_markers.clear()
  e=cameras[code]
  cam=bpy.data.cameras.new('%02d  •  %s'%(j,name))
  ob=bpy.data.objects.new('Study %02d  •  %s'%(j,name),cam)
  sc.collection.objects.link(ob)
  ob.rotation_mode='QUATERNION'
  cam.sensor_fit='HORIZONTAL'
  cam.sensor_width=36.
  cam.dof.use_dof=True
  cam.dof.aperture_fstop=8.
  cam.dof.aperture_blades=9
  cam.clip_end=1800.
  cam.passepartout_alpha=.985
  sc.camera=ob
  cam.lens=e['lens']
  cam.shift_x,cam.shift_y=e['shift']
  cam.clip_start=e['clip']
  cam.dof.focus_distance=e['focus']
  ob.location=e['x']
  p,q,h=e['angles']
  ob.rotation_quaternion=Quaternion((0,0,1),rad(-p))@Quaternion((1,0,0),rad(90+q))@Quaternion((0,0,1),rad(h))
  r=sc.render
  r.resolution_x=3152;r.resolution_y=2*round(3152*e['aspect']*.5)
  r.resolution_percentage=100
  r.use_motion_blur=False
  r.filepath='//Frames/View_%02d_'%j
  sc.frame_start=sc.frame_end=e['frame']
  sc.frame_set(e['frame'])
  sc.cycles.samples=196;sc.cycles.adaptive_min_samples=24;sc.cycles.adaptive_threshold=.018
  for k in ['Film','Sound and finishing']:
   if k in sc.keys():del sc[k]
  sc['Source']='Golden Gate NRA, Park Archives. '+credit
  sc['Reference']=archive[code]['record']
  sc['View']='Estimated camera. Shares architecture, people and water with the film.'
  sc['Exposure']='Frame %d  •  %d × %d'%(e['frame'],r.resolution_x,r.resolution_y)
  print('VIEW',sc.name,sc.camera.name,e['frame'],flush=True)
def addsound(film):
 ed=film.sequence_editor_create()
 for track,key,title,c in [(1,'Water-and-gallery','Water and gallery','COLOR_04'),(2,'An-afternoon-at-Sutro-Baths','An afternoon at Sutro Baths','COLOR_02')]:
  p=sounddir/(key+'.wav')
  raw='//Packed/'+p.name
  temp=Path(bpy.path.abspath(raw))
  assert temp.parent.parent.resolve()==(root/'scene').resolve() and not temp.exists()
  temp.parent.mkdir(exist_ok=True)
  temp.write_bytes(p.read_bytes())
  strip=ed.strips.new_sound(title,raw,channel=track,frame_start=1)
  strip.select=False;strip.show_waveform=True;strip.color_tag=c
  strip.volume=1.;strip.pan=0.
  ed.channels[track].name='Hall' if track==1 else 'Score'
  print('AUDIO',track,strip.name,strip.frame_final_start,strip.frame_final_end,strip.mute,strip.volume,p.stat().st_size,flush=True)
  so=strip.sound;so.name=title
  print('Sound',so.name,[n for n in dir(so) if 'pack' in n or 'file' in n],flush=True)
  so.pack()
  assert so.packed_file and so.packed_file.size==p.stat().st_size
  so.filepath=raw
  temp.unlink()
  assert strip.frame_final_start==1 and strip.frame_final_end==1441
 film.render.use_sequencer=False
 film.audio_volume=1.
 film['Sound and finishing']='Stereo score and hall sounds in the sequencer. The MP4 has a separate optical grade.'
 print('Audio done',len(bpy.data.sounds),film.render.use_sequencer,flush=True)
def mixdown(test):
 p=str(sounddir/('blender-'+('mini' if test else 'full')+'.wav'))
 ret=bpy.ops.sound.mixdown(filepath=p,check_existing=False,accuracy=128,container='WAV',codec='PCM',format='S24',channels='STEREO',mixrate=48000)
 print(ret,p,flush=True)
def main(test=False,validate=False):
 dst=root/'scene'/('MINI.blend' if test else 'ALBUM.blend')
 if not validate:
  if test:bpy.ops.wm.save_as_mainfile(filepath=str(root/'scene'/'stub.blend'),compress=True)
  if not test:bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
  film=bpy.context.scene
  film.frame_start=1;film.frame_end=1440
  film.render.fps=24;film.render.fps_base=1.
  film.frame_set(1)
  print('FILM',film.name,film.camera.name,flush=True)
  addstudies(film)
  addsound(film)
  if not test:notes(film)
  bpy.context.view_layer.update()
  print('DIRS',bpy.utils.blend_paths(absolute=False,packed=False),flush=True)
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(dst),relative_remap=False,compress=True)
 else:
  bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=True,use_scripts=False)
  f=bpy.context.scene
  print('Open check',f.name,f.frame_current,f.render.use_sequencer)
  print('NU',[(x.name,len(x.objects),x.camera.name,x.frame_current,x.frame_end,len(x.timeline_markers),len(x.sequence_editor.strips) if x.sequence_editor else 0) for x in bpy.data.scenes])
  for item in bpy.data.sounds:
   print('PACK',item.filepath,item.packed_file.size if item.packed_file else 'None')
   assert item.packed_file and item.filepath.startswith('//Packed/')
  print('DIRS',bpy.utils.blend_paths(absolute=False,packed=False))
  if "mix" in sys.argv:mixdown(test)
  if test:
   f.render.engine='CYCLES'
   f.cycles.samples=2;f.cycles.use_denoising=False
   f.render.resolution_x=320;f.render.resolution_y=180
   f.render.image_settings.file_format='PNG'
   f.render.filepath=str(root/'previews'/'suitetest.png')
   bpy.ops.render.render(write_still=True)
  else:check(f)
def notes(film):
 text=next(t for t in bpy.data.texts if t.name.startswith('READ ME'))
 body=text.as_string()
 body=body.replace('The delivered MP4\nadds a finishing pass and stereo soundtrack outside Blender.',"""The released MP4
includes a separate optical grade and a stereo mix.

The Video Sequencer contains two packed stereo sound strips. Channel 1
carries water, people and the sound of the hall. Channel 2 is the original
music. Mute either strip for a separate pass. At unity gain they sum to the
film mix. Both start on frame 1, at 48 kHz and 24-bit. Opening the scene
requires no external audio files.

The Scene menu also offers four stationary views, each aligned to a Park
Archives photograph. Each opens at its chosen frame, aspect and focus.
The four scenes share the cast, light and structure with the moving camera,
so changes to objects in one view carry through to the others. A few
cameras omit the near gallery with the clipping plane. See the Reference
Views text for the archive links.

Choose the Sutro Baths scene to return to the 60-second camera move.""")
 text.clear()
 text.write(body)
 z=bpy.data.texts.new('Reference Views')
 z.write("""SUTRO BATHS     /     PHOTOGRAPHIC STUDIES

All four photographs are held by the Golden Gate National Recreation
Area, Park Archives. Each scene in Blender is a new camera study. The
camera positions are estimates based on the columns, roofs and deck.
The 1900 view and the undated clock photograph show the clock in
different positions. The model uses the placement within the arch.
The south slide follows the Billington photograph.
""")
 for sc in sorted(bpy.data.scenes,key=lambda c:c.name):
  if sc.name.startswith('View '):
   z.write('\n'+sc.name+'\n'+sc['Exposure']+'\n'+sc['Source']+'\n'+sc['Reference']+'\n')
 prompt=bpy.data.texts.new('Film brief')
 prompt.write((root.parent/'outputs'/'Sutro-Baths-prompt.md').read_text())
def check(f):
 assert f.name.startswith('Sutro Baths') and f.frame_start==1 and f.frame_end==1440 and f.frame_current==1
 assert len(bpy.data.scenes)==5 and len(bpy.data.sounds)==2
 assert len(f.sequence_editor.strips)==2 and not f.render.use_sequencer
 assert all((s.frame_final_start,s.frame_final_end,s.volume,s.mute)==(1,1441,1.,False) for s in f.sequence_editor.strips)
 assert all(s.use_fake_user and s.frame_current==s.frame_start==s.frame_end and s.camera.name.startswith('Study') for s in bpy.data.scenes if s!=f)
 assert f.render.engine=='CYCLES' and f.render.resolution_x==3840 and f.render.resolution_y==2160 and f.render.fps==24 and f.render.fps_base==1
 assert f.cycles.samples==144 and len(f.timeline_markers)==11 and len(f.objects)==2491 and len(bpy.data.objects)==2615
 assert len(bpy.data.actions)==3230
 assert not bpy.data.libraries
 im=[i for i in bpy.data.images if i.users and i.source=='FILE']
 assert len(im)==109 and all(i.packed_file and i.filepath.startswith('//Packed/') for i in im)
 assert all(t.as_string().strip() for t in bpy.data.texts)
 assert any('The Video Sequencer contains' in t.as_string() for t in bpy.data.texts)
 import numpy as np
 vals=np.load(root/'geometry'/'sub7.npy')
 for fc in (1,52,414,458,547,724,812,944,1053,1440):
  f.frame_set(fc)
  q=vals[fc-1]
  assert np.allclose(f.camera.location,q[:3],rtol=.00001) and abs(f.camera.data.lens-q[6])<.001
  print('Frame',fc,q[:3].round(4),round(f.camera.data.lens,4),flush=True)
 print('CHECK film, studies, audio, assets and animation complete',flush=True)
if __name__=='__main__':main('test' in sys.argv,'validate' in sys.argv)
