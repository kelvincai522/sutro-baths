"""Build and reopen the two pressure events, on top of the northern slide."""
from pathlib import Path
s=Path('weir.py').read_text()
s=s.replace("'WEIR.blend' if check else 'ARCH.blend'","'CURL.blend' if check else 'WEIR.blend'")
s=s.replace("else 'WEIR.blend')\nimport boweye","else 'CURL.blend')\nimport boweye")
q=s.index('if not check:\n print(\'Rider')
e=s.index(' sc.sequence_editor_clear()',q)
s=s[:q]+'''from impact import native as entry,tinges
from pummel import light as reflected,weave
import catchturn,winding,firstresponse,belay,perch
take=args[args.index('event')+1] if 'event' in args else 'pearl'
chamber=root/'impact'/'sound'
if not check:
 for label in (catchturn.BODY,catchturn.DETAIL,belay.BODY,belay.TRIM):
  o=sc.objects[label]
  if o.data.users>1:o.data=o.data.copy()
 print('The first swimmer',catchturn.apply(sc),flush=True)
 print('Shoulder seam',winding.apply(sc),flush=True)
 print('Bathers on the board',firstresponse.apply(sc),flush=True)
 print('Close-up at the rings',belay.apply(sc),flush=True)
 print('Attendant and sitter',perch.apply(sc),flush=True)
 print('Wool, hair, skin',tinges.apply(sc),reflected.apply(sc),flush=True)
 print('Cloth relief',weave.apply(sc),flush=True)
 print('Air entrainment',entry.apply(sc,take),flush=True)
''' +s[e:]
s=s.replace("chute/'sound'","chamber")
i=s.index('THE NORTH SLIDE\n\nFollow')
j=s.index('""")',i)
s=s[:i]+'''UNDER THE SPRINGBOARD

The swimmer's shoulders roll as he pushes off, then straighten for
the entry. Each crest, moving strand and trail of air reads a recorded
water simulation. The nearest six spectators turn and gesture on
separate beats. The wet fabric responds to local stretch.

Frame 415   The hands line up in front of the head.
Frame 417   Both sets of fingertips enter the pool.
Frame 423   The last heel slips under.
Frame 445   The crown of the head breaks the surface.
Frame 453   One hand returns to the water.

THE FLYING RINGS

Watch the seated swimmer follow the falling body with his head while
the hands brace against the edge. Under load the hanging swimmer's
shoulders turn towards the two grips at different heights. He releases
the lower loop first and each of the ropes swings free.

Frame 578   Seated on the end of the springboard.
Frame 589   Loading the two shoulders as the legs straighten.
Frame 596   The nearer fingers let go.
Frame 597   The second palm opens.
Frame 605   The first foot enters the water.

The two stereo stems include each damped creak of the ropes and the
bubble sounds from the moving hands. The camera carries the listener
under the surface with the swimmer. The simulation is baked into the
project. Moving the armatures will leave the recorded water in place.
''' +s[j:]
q=s.index('hand_check(sc)\nnative.verify(')
s=s[:q]+'''assert 'THE FLYING RINGS' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
assert winding.GROUP in sc.objects[catchturn.BODY].modifiers
assert winding.GROUP in sc.objects[catchturn.DETAIL].modifiers
assert perch.SEAT in sc.objects[perch.FIGURE[445]].modifiers
print('Springboard',tinges.validate(sc),entry.verify(sc,take),flush=True)
print('Two rings',belay.verify(sc),reflected.verify(sc),flush=True)
''' +s[q:]
assert 'WEIR.blend' in s[:1300] and 'CURL.blend' in s[:1300]
compile(s,'curl.py','exec')
Path('curl.py').write_text(s)
