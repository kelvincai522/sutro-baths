"""Assemble the high board and listener on the verified SURF scene."""
from pathlib import Path
r=Path(__file__).parent
old=(r/'surf.py').read_text()
s=old.replace("'SURF.blend' if check else 'BAY.blend'","'ARCH.blend' if check else 'SURF.blend'")
s=s.replace("dest=root/'scene'/'SURF.blend'","dest=root/'scene'/'ARCH.blend'")
s=s.replace("ref=np.load(root/'geometry'/'sub8.npy')","import boweye\nref=boweye.path()")
prefix='''import swanfall,highsun,dilation,suite
from onlookers import actor as board_actor
if not check:
 assert np.array_equal(boweye.apply(sc),ref)
 for name in (swanfall.BODY,swanfall.DETAIL):
  o=sc.objects[name]
  print('Isolate upper board',name,o.data.users,flush=True)
  if o.data.users>1:o.data=o.data.copy()
 d=swanfall.apply(sc)
 assert d['actor']==444 and d['curves']>0
 print('Takeoff',d,flush=True)
 print('In the sun',highsun.apply(sc),flush=True)
 for k in dilation.TARGETS:
  o=board_actor(sc,k)
  if o.data.users>1:o.data=o.data.copy()
 print('Response of the material',dilation.apply(sc),flush=True)
 # Replace the original interleaved effects, score and perspective by
 # the synchronized reprint. Sound datablocks are packed on creation.
 sc.sequence_editor_clear()
 for so in list(bpy.data.sounds):
  assert so.users==0,(so.name,so.users)
  bpy.data.sounds.remove(so)
 suite.sounddir=root/'balcony'/'tracks'/'locked'
 suite.addsound(sc)
 txt=bpy.data.texts['Film brief']
 txt.clear()
 txt.write((root.parent/'outputs'/'Sutro-Baths-prompt.md').read_text())
 note=next(t for t in bpy.data.texts if t.name.startswith('READ ME'))
 note.write("""
THE HIGH BOARD

The shutter leaves the slide, climbs with the diver and holds him in
frame as his fingertips enter the water. The low point of the board
precedes takeoff. His last toe leaves near frame 812. His hands meet
the surface just before frame 842. Advance a few frames more to see
the crest expand under the returning feet.

Layered shoulder, finger and wrist corrections travel with the bones.
The shoulder and jersey carry their own area measurements. Look for
Surface stretch on the diver and his neighbours. The material reads
the change from the neutral shape after the rig has moved.

Look back at the people on the platform. The direction of the eyes,
the support of a hand on the railing and the sound of palms meeting
use the same timeline. The room response follows the listener along
the flight from the board down to the water.

The separate exterior study has its own camera and field recordings.
The full minute follows the interior camera.
""")
 sc.frame_set(1);bpy.context.view_layer.update()
assert 'THE HIGH BOARD' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
assert all(l.is_valid for l in bpy.data.node_groups[dilation.SUPPORT].links)
for k in dilation.TARGETS:
 o=board_actor(sc,k)
 assert o.modifiers['Surface stretch'].node_group==bpy.data.node_groups[dilation.SUPPORT]
 assert o.data.attributes[dilation.REST].domain=='FACE' and 'Knitted cloth and skin' in o
assert len(bpy.data.sounds)==2
'''
s=s[:s.index('if not check:')]+prefix+s[s.index('pool=sc.objects['):]
s=s.replace("root/'sound'/'tracks'/'edit'/Path", "root/'balcony'/'tracks'/'locked'/Path")
s=s.replace('766,801,802,815,824,838,849','748,750,751,766,783,790,801,802,805,810,811,812,815,824,831,833,838,841,842,843,846,849')
s=s.replace('916,930,941,950','916,930,937,941,948,949,950')
s=s.replace("print('Checked',len(sc.objects)","if check and 'mixdown' in args:\n suite.sounddir=root/'balcony'/'tracks'/'locked'\n suite.mixdown(False)\nprint('Checked',len(sc.objects)")
s=s.replace("if not check:\n bpy.context.preferences","if not check and 'trial' not in args:\n bpy.context.preferences")
(r/'hangtime.py').write_text(s)
print('Assembled',s.count('\n'),'lines.')
