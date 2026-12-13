from pathlib import Path
p=Path('seafoam.py').read_text().replace('SEAFOAM.blend','PEARL.blend').replace('BRINE.blend','SEAFOAM.blend')
a=p.index('if not check:\n import tideworks')
b=p.index('gallery=json.loads')
p=p[:a]+"""if not check:
 import salon,upstairs,westwave
 assert len(salon.apply(sc))==42
 upper=upstairs.apply(sc)
 assert upper['objects']==19,upper
 print('Upper gallery',upper,flush=True)
 assert westwave.apply(sc)==4
 note=next(t for t in bpy.data.texts if t.name.startswith('READ ME'))
 note.write('''

GALLERY PORTRAITS

Look closely at the group passing the clock. The man in spectacles
rests his palms and fingers against the polished rail. The lady in
pink speaks to a man with a carnation. Behind them the spectators
follow the swimmers.

For forty-two of these portraits and poolside performances the eyes
and lower jaw drive additional movement around the lids, cheeks and
lips. Look under Portrait modeling on the body mesh to see the
animation. Cut, weave, hat trim and hair are individual to the
eighteen closest patrons of the gallery.

Through the west windows there is a dark wet line around the rock
and a band of broken foam where the swell reaches the shore.
''')
 sc.frame_set(1);bpy.context.view_layer.update()
for k in (131,135,136,144,556,557):
 assert 'Portrait modeling • '+str(k) in bpy.data.node_groups
 assert len(bpy.data.node_groups['Portrait modeling • '+str(k)].animation_data.action.fcurves)==4
assert 'Surf distance' in sc.objects['Pacific • ocean swell breaking toward shore'].data.attributes
"""+p[b:]
p=p.replace('==2584','==2603').replace('==2708','==2727')
Path('pearl.py').write_text(p)
