"""One native file for the additional long-pool strokes, ladders, and impacts."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
s=(ROOT/'tower.py').read_text()
s=s.replace("'TOWER.blend' if check else 'DAWN.blend'","'DELTA.blend' if check else 'TOWER.blend'").replace("else 'TOWER.blend')\nimport boweye","else 'DELTA.blend')\nimport boweye")
s=s.replace("if 'run' in args else 'skim'","if 'run' in args else 'flap'")
s=s.replace("==2667","==3173").replace("==2791","==3297").replace("==115\n","==121\n")
s=s.replace("assert len(sc.objects[sills.booth].data.polygons)==33090","assert len(sc.objects[sills.booth].data.polygons)==32550")
s=s.replace("node_group.name=='Spindrift • at the lip'","node_group.name==(north.MIST if name=='north' else 'Spindrift • at the lip')")
s=s.replace("if 'event' in args else 'pearl'","if 'event' in args else 'ribbon'")
a=s.index("if not check:\n print('At the clock'")
b=s.index("assert 'PAST THE CLOCK'",a)
s=s[:a]+'''from whitecap import native as longpool
from footfall import rebound as highentry
from wake79 import rebound as north
import uncoil,billow,mooring,seambend,shorecrowd,forelock
from oars import native as shallow
import stepaway,boardwatch,spraylock,frontwatch,cling,wetcollar
strokes='chalk'
tuck='glaze'
seated='froth79'
def update(label,fn,*values):
 now=fn(sc,*values)
 print('Install' if fn.__name__=='apply' else 'Check',label,now,flush=True)
passes_delta=[
 ('Swimmers',longpool,(strokes,)),
 ('Ripples',shallow,('rowlock',)),
 ('Deck',shorecrowd,()),
 ('By the board',wetcollar,()),
 ('First rail',frontwatch,()),
 ('Ladder',stepaway,()),
 ('Lifeguard',boardwatch,()),
 ('Air trail',cling,()),
 ('Board',seambend,()),
 ('Gallery',mooring,()),
 ('Hairlines',forelock,()),
 ('Wet hair',spraylock,()),
 ('Balance',uncoil,()),
 ('Falling water',billow,(chute/'packed',)),
 ('North entry',north,(seated,)),
 ('High entry',highentry,(tuck,))]
if not check:
 for label,module,params in passes_delta:update(label,module.apply,*params)
 txt=bpy.data.texts['Film brief']
 txt.clear()
 txt.write((root.parent/'outputs'/'Sutro-Baths-prompt.md').read_text())
 note=next(t for t in bpy.data.texts if t.name.startswith('READ ME'))
 note.write("""
SWIMMERS AND SPECTATORS

Frame 26    Look down at the changes of balance by the rail.
Frame 49    Water slips off the sculling hand just under the balcony.
Frame 265   Follow the recovering hand of the swimmer near the lens.
Frame 346   Watch the third wake enter the end of the plunge.
Frame 378   A bather brushes water from the side of his head.
Frame 395   The swimmer on the ladder brings one foot over the deck.
Frame 424   A trail of air follows the diver down beneath the surface.
Frame 683   Look along the rail for the ladders. Each handrail
            turns back into a post beside the opening.
Frame 716   The rider leans through the bend, with one heel
            still pressing into the water.
Frame 726   The first heel enters the long pool.
Frame 825   Two people on the deck turn after the diver.
Frame 842   The fingertips touch. Look for the wave under the hands.

There are three additional surface fields for the swimmers between
frames 232 and 389. Select Long plunge • recovery in the Outliner
to find the spray. The water near the hands, shoulders, feet and
crown of the head follows the changing pose and the moving fabric.

Three more fields follow the wrists of the treading swimmers at the
shallow end. Frame 1 is already in motion. The opening crowd shifts
its weight on the planks while the man in the dark jersey claps.

In the spring dive, the aerated water includes a film of air shed from
the moving body. Each parcel travels with the wet clothing or skin for
a short interval, then moves with the local water until it disperses.

The surface of the brass run is independent of the falling sheets at
the lip. Each strip of water follows the local speed of the discharge
and narrows as it falls. Once the rider leaves the slide, the spray
in the pool is driven by a second simulation of his landing.

The two close entries and the swimming strokes were sampled from
the moving skin of the bathers. Their meshes, air bubbles, wakes
and motion across the shutter are stored here. If you move a swimmer
or change a dive, the original timing of the water will stay in place.
""")
 sc.frame_set(1);bpy.context.view_layer.update()
assert 'SWIMMERS AND SPECTATORS' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
for label,module,params in passes_delta:update(label,module.verify,*params)
''' +s[b:]
assert "if 'out' in args else 'DELTA.blend'" in s
assert "==121" in s and "==32550" in s
(ROOT/'delta.py').write_text(s)
