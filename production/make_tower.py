"""Integrate the two western chutes, fitted clothing and late gallery performances into the production file."""
from pathlib import Path
s=Path('dawn.py').read_text()
s=s.replace("'DAWN.blend' if check else 'CURL.blend'","'TOWER.blend' if check else 'DAWN.blend'")
s=s.replace("else 'DAWN.blend')\nimport boweye","else 'TOWER.blend')\nimport boweye")
i=s.index("chamber=root/")
j=s.index(" sc.sequence_editor_clear()",i)
s=s[:i]+'''from rushing import both
import passing,turning,lacing,footboard
rehearse='rehearse' in args
if not rehearse:import doubleride
run='salt'
water='wet' if rehearse else 'copper'
chamber=root/'rushing'/'cache'/(water+'-sound')
if not check:
 print('At the clock',turning.apply(sc),flush=True)
 print('At the guard chair',footboard.apply(sc),flush=True)
 print('Along the divider',passing.apply(sc),flush=True)
 print('Hand-sewn jersey',lacing.apply(sc),flush=True)
 if not rehearse:print('Last slides',doubleride.apply(sc),flush=True)
 print('Chute water',both.apply(sc,water),flush=True)
''' + s[j:]
i=s.index('""")',s.index('FROM THE SOUTH GALLERY\n'))
s=s[:i]+'''
PAST THE CLOCK

Frame 995   Find the man in a top hat at the gallery rail to the
            left of the clock.
Frame 1080  On the next walkway two bathers turn to the slide.
Frame 1132  The rider leaves the lip of the warm plunge.
Frame 1166  A second pair looks over the rail towards a swimmer.
Frame 1265  A woman in the foreground waves towards the slide.
Frame 1330  The last rider leaves the western slide.

Each rider has her or his own movement. On each slide the flow of
water responds to contact with the suit. The water on the two runs
is stored inside this file, as are the ripples and the sound of the
entry. When isolating one of the slides for study, keep the clock on
the camera timeline. The film uses one continuous move.

An additional exterior flight is available in the companion scene,
Sutro-Baths-Western-Shore.blend. The two scenes are independent.
''' +s[i:]
s=s.replace('Each rider has her or his own movement.', 'The two riders move independently.')
i=s.index("assert 'FROM THE SOUTH GALLERY'")
s=s[:i]+'''assert 'PAST THE CLOCK' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
print('At the clock',turning.verify(sc),flush=True)
print('At the guard chair',footboard.verify(sc),flush=True)
print('Along the divider',passing.verify(sc),flush=True)
print('Guard costume',lacing.verify(sc),flush=True)
if not rehearse:print('Western pair',doubleride.verify(sc),flush=True)
print('Water on the western chutes',both.verify(sc,water,full=check),flush=True)
''' + s[i:]
s=s.replace('==2665','==2667').replace('==2789','==2791').replace('==111\n','==115\n')
Path('tower.py').write_text(s)
