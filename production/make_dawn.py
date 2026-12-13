"""A portable first plunge with two new jumps and a gallery response."""
from pathlib import Path
s=Path('curl.py').read_text()
s=s.replace("'CURL.blend' if check else 'WEIR.blend'","'DAWN.blend' if check else 'CURL.blend'")
s=s.replace("else 'CURL.blend')\nimport boweye","else 'DAWN.blend')\nimport boweye")
i=s.index("chamber=root/")
j=s.index(" sc.sequence_editor_clear()",i)
s=s[:i]+'''from inlet import native as strand,sculls,jersey
import plunge,ebb,firstranks
chamber=root/'inlet'/'sound'
run='salt'
if not check:
 print('The two jumps',plunge.apply(sc),flush=True)
 before=shallows.tracks(sc)
 print('The three sculls',ebb.apply(sc),flush=True)
 print('Rebinding the wake',sculls.apply(sc,before),flush=True)
 print('Early on the deck',firstranks.apply(sc),flush=True)
 print('Skin and fibre',jersey.apply(sc),flush=True)
 print('Jump and return',strand.apply(sc,run),flush=True)
''' + s[j:]
q=s.index('UNDER THE SPRINGBOARD\n')
e=s.index('""")',q)
s=s[:q]+'''FROM THE SOUTH GALLERY

At the start of the shot, follow the bathers in the water across
the lower part of the frame. Look for the first man leaving the board.
Watch for a second jump as a spectator on the deck raises
a hand to the people by the water.

Frame 14    A hand just grazes the surface of the pool.
Frame 28    A second swimmer reaches across to a neighbour.
Frame 44    The first jumper throws up a ring of spray.
Frame 51    A nearby swimmer raises a hand and turns.
Frame 177   The second pair of feet breaks the surface.

The hands and head that come back through the water have their own
sounds. Unmute Water and gallery in the Video Sequencer to hear the
pool on its own, with the music muted. The contact fields and the
movement of the air and water are baked into the scene. A change
to the action of either jumper will leave the original splash in place.
''' +s[e:]
i=s.index("assert 'THE FLYING RINGS'")
s=s[:i]+'''assert 'FROM THE SOUTH GALLERY' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
assert len(firstranks.SUBJECTS)==19
for k in (441,442):
 assert 'The first two jumps' in sc.objects['Jump into the plunge  ·  '+str(k)]
assert sculls.verify(sc)>78000
print('First jumps and cloth',strand.verify(sc,run),jersey.verify(sc),flush=True)
''' +s[i:]
Path('dawn.py').write_text(s)
