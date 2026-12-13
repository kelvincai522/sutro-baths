"""Assemble the next portable revision and retain all the earlier audits."""
from pathlib import Path
root=Path(__file__).resolve().parent
s=(root/'hangtime.py').read_text()
s=s.replace("('ARCH.blend' if check else 'SURF.blend')","('WEIR.blend' if check else 'ARCH.blend')")
s=s.replace("dest=root/'scene'/'ARCH.blend'","dest=root/'scene'/(args[args.index('out')+1] if 'out' in args else 'WEIR.blend')")
i=s.index('if not check:')
j=s.index("assert 'THE HIGH BOARD'")
s=s[:i]+'''from hydraulics import native
import landings,riderweight,againstlight
source_id=args[args.index('run')+1] if 'run' in args else 'skim'
chute=root/'hydraulics'/'cache'/source_id
def hand_check(sc):
 hand=sc.objects[landings.NAMES[233]]
 assert landings.HOLD in hand.modifiers
 for field in landings.FIELDS:assert field in hand.data.attributes
 assert sc.objects[landings.NAMES[226]].parent is not hand.parent
 assert all(ln.is_valid for ln in hand.modifiers[landings.HOLD].node_group.links)
 assert native.NAME in sc.objects
 for ob in (native.NAME,native.BED,native.VEIL):
  assert all(ln.is_valid for ln in sc.objects[ob].modifiers[-1].node_group.links)
 assert 'THE NORTH SLIDE' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
if not check:
 print('Rider',riderweight.apply(sc),flush=True)
 print('Landings',landings.apply(sc),flush=True)
 print('Balcony',againstlight.apply(sc),flush=True)
 foam=native.install(sc,chute/'packed')
 print('Fluid calculations',foam.name,flush=True)
 sc.sequence_editor_clear()
 for so in list(bpy.data.sounds):
  assert so.users==0,(so.name,so.users)
  bpy.data.sounds.remove(so)
 suite.sounddir=chute/'sound'
 suite.addsound(sc)
 txt=bpy.data.texts['Film brief']
 txt.clear()
 txt.write((root.parent/'outputs'/'Sutro-Baths-prompt.md').read_text())
 note=next(t for t in bpy.data.texts if t.name.startswith('READ ME'))
 note.write("""
THE NORTH SLIDE

Follow the two heels down the wet brass, then watch them lift one at
a time. The computed film of water responds to the rider's position
and speed. The coordinates and rates of motion live in the two North
slide EXRs inside this project. Each shutter reads the sample beneath
the heel, together with its local thickness and aeration.

Frame 685   Across from the slide, a bather catches the first rung.
Frame 717   One heel skims the sheet as the rider crosses the curve.
Frame 722   Water leaves the brass in a surge.
Frame 726   The heels reach the pool.
Frame 733   The swimmer lets go of the ladder.

One swimmer rests and one moves out of the way. In the gallery, look
for the brow wipe, the hands on the rail and a turn towards the rider.
The reflected sound in the hall follows the camera. The three visible
sources in this part of the shot are the wet slide, the ladder and the
splash.

All motion is already part of the file. Changes to an armature do
not recompute a fluid simulation. For a clean pass leave the two
North slide maps set to Non-Color.
""")
 sc.frame_set(1);bpy.context.view_layer.update()
hand_check(sc)
native.verify(sc,chute/'packed')
for frame in (650,660,695,716,718,720,721,722,723,724,726,744,758,774,778):
 native.confirm(sc,chute/'packed',frame,verbose=True)
if check:
 for f in (716,722):
  for dt in (-.164,.164):
   native.confirm(sc,chute/'packed',f,dt,True)
sc.frame_set(1)
print('Verified the two ladder bathers and the northern chute',flush=True)
''' +s[j:]
s=s.replace('len(sc.objects)==2664','len(sc.objects)==2665').replace('len(bpy.data.objects)==2788','len(bpy.data.objects)==2789').replace("startswith('//Packed/'))==109","startswith('//Packed/'))==111")
s=s.replace("root/'balcony'/'tracks'/'locked'","chute/'sound'")
# For the audio-only test do not spend time evaluating all the character
# rigs. The exclusions are made in memory after validating the saved file.
s=s.replace(" suite.mixdown(False)",''' for layer in bpy.context.view_layer.layer_collection.children:
  layer.exclude=True
 bpy.context.view_layer.update()
 suite.mixdown(False)''')
(root/'weir.py').write_text(s)
