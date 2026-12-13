from pathlib import Path
p=Path('pearl.py').read_text().replace('PEARL.blend','SUNRISE.blend').replace('SEAFOAM.blend','PEARL.blend')
a=p.index('if not check:\n import salon')
b=p.index('for k in (131,135')
p=p[:a]+"""if not check:
 import hero, onlookers, lowerlight, faces, gather, releasewater, theatre, sills, nosing, flyoff
 assert hero.apply(sc,(444,83))==[444,83]
 onlookers.apply(sc)
 assert lowerlight.northwall(sc)==1
 assert faces.apply(sc)==18
 assert len(gather.apply(sc))==2
 print(releasewater.apply(sc),flush=True)
 assert len(theatre.apply(sc))==5
 assert sills.apply(sc)==[1076,196]
 assert nosing.cheeks(sc)==13
 flyoff.apply(sc,444)
 note=next(t for t in bpy.data.texts if t.name.startswith('READ ME'))
 note.write('''

NORTH END

As the slide comes into view at the thirty-second mark, watch the
short sheet of water carried by the rider. Its leading edge moves
with the bather for a few frames, breaks apart and falls back.

On the springboard the wet wool, fingers and toes give off a few
drops as the diver springs free. Those little arcs carry each part
of the body’s velocity at release. They were computed at 288 Hz and
stored on the object named Swan • water cast off at takeoff.

The timber edges catch thin lines of sunlight. You can find the
plates, pins and collars in Diving gallery • handrail fittings.
Two bathers now wear individual towels animated across the shoulders.

Look again at the clock. The man in the tall hat raises his right
hand as he speaks. His other hand remains on the rail. The two
people beside him are following the conversation, while a second
exchange begins between the women on the right.
''')
 sc.frame_set(1);bpy.context.view_layer.update()
import releasewater,sills
assert releasewater.PASS in sc.objects[releasewater.BED].modifiers
assert sum(a.name.startswith(releasewater.BANK) for a in sc.objects[releasewater.BED].data.attributes)==79
assert len(sc.objects[sills.booth].data.polygons)==33090
for n in sills.GALLERY[:2]:
 assert 'Rounded by hand' in sc.objects[n].modifiers
for k in (444,83):
 assert 'Portrait modeling • '+str(k) in bpy.data.node_groups
falling=sc.objects['Swan • water cast off at takeoff']
assert len(falling.data.shape_keys.key_blocks)==48
assert len(falling.data.vertices)==6500
for v in (581,542):
 o=sc.objects['Bather • Creased bathing towel '+str(v)]
 assert o.parent.type=='ARMATURE' and len(o.data.shape_keys.key_blocks)==3
print('Checked release of the slides and the swan dive, portraits and the gallery woodwork',flush=True)
"""+p[b:]
p=p.replace('==2603','==2607').replace('==2727','==2731')
p=p.replace('ward={}\n',"""ward={'towel '+str(i): (sc.objects['Bather • Creased bathing towel '+str(i)],(f0,1443)) for i,f0 in [(581,743),(542,950)]}
ward['dive spray']=falling,(802,849)
ward['bead']=sc.objects[sills.booth],(725,1443)
""")
p=p.replace('605,723,727,735,766,824,838,852,864,865,883,930,952','605,663,664,720,721,723,724,725,727,735,743,766,801,802,815,824,838,849,850,852,864,865,883,916,930,941,950,952')
Path('sunrise.py').write_text(p)
src=Path('photoplay6.py').read_text().replace('render-stage4','render-stage5').replace('render-and-pearl','render-and-sunrise').replace('2603','2607')
src=src.replace("old.count(' 577 ]')==1 and 'scene/SEAFOAM.blend", "old.count(' 721 ]')==1 and 'scene/PEARL.blend").replace('logs/pearl','logs/sunrise')
src=src.replace('file scene/PEARL.blend','file scene/SUNRISE.blend').replace("'seafoam','pearl'","'seafoam','pearl','sunrise'").replace("expected='PEARL'", "expected='SUNRISE'").replace("in ('SEAFOAM','PEARL')","in ('SEAFOAM','SUNRISE')")
src=src.replace('Revised facial motion, tailored and moving textiles, gallery detail, shore birds and foam mask.', 'Three slide exits, dives, platform and clock exchanges, cloth, joint and casing details.')
Path('photoplay7.py').write_text(src)
