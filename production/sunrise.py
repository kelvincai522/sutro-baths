"""Verify the updated moving camera and the foreground performances in the portable scene."""
from pathlib import Path
import bpy,os,sys,math,json,numpy as np
from mathutils import Matrix
from hashlib import sha256
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:]
check='check' in args
src=(args[args.index('src')+1] if 'src' in args else ('SUNRISE.blend' if check else 'PEARL.blend'))
origin=root/'scene'/src
dest=root/'scene'/'SUNRISE.blend'
ref=np.load(root/'geometry'/'sub8.npy')
bpy.ops.wm.open_mainfile(filepath=str(origin),load_ui=True,use_scripts=False)
sc=bpy.context.scene
from castdetails import ROLES
from cabinet import WINDOWS,NEAR
if not check:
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
for k in (131,135,136,144,556,557):
 assert 'Portrait modeling • '+str(k) in bpy.data.node_groups
 assert len(bpy.data.node_groups['Portrait modeling • '+str(k)].animation_data.action.fcurves)==4
assert 'Surf distance' in sc.objects['Pacific • ocean swell breaking toward shore'].data.attributes
gallery=json.loads((NEAR/'silver.json').read_text())
planks=json.loads((NEAR/'ribbon.json').read_text())
assert len(gallery)==18 and len(planks)==6
ward={'towel '+str(i): (sc.objects['Bather • Creased bathing towel '+str(i)],(f0,1443)) for i,f0 in [(581,743),(542,950)]}
ward['dive spray']=falling,(802,849)
ward['bead']=sc.objects[sills.booth],(725,1443)
for rec,prefix in ((gallery,'North gallery • dress details '),(planks,'Bathers at the rail • ')):
 for k,x in rec.items():
  owner=bpy.data.objects[x['name']]
  added=bpy.data.objects[prefix+k]
  assert added.parent==owner.parent==next(m for m in added.modifiers if m.type=='ARMATURE').object
  assert len(added.vertex_groups)==len(owner.vertex_groups)==25
  assert len(added.data.materials)==len(x['mats'])
  assert len(added.data.vertices)==x['verts'] and len(added.data.polygons)==x['tris']
  assert all(added.name in s.objects for s in bpy.data.scenes)
  fit=np.load(NEAR/(x['file']+'.npz'))['fit']
  if len(fit):
   assert owner.modifiers.get('Tailoring') is not None
   got=np.empty_like(fit);tag='Shoulder dart' if k=='621' else 'Gather'
   owner.data.attributes[tag].data.foreach_get('vector',got.ravel())
   assert np.max(np.abs(fit-got))<1e-7
  dressed=(452,1440) if rec is gallery or k=='622' else WINDOWS[int(k)][::3]
  for fc in added.animation_data.action.fcurves:
   assert all((fc.evaluate(f)>.5)==(not dressed[0]<=f<=dressed[1]) for f in range(1,1441))
  ward[k]=added,dressed
  if rec is planks:
   slot=list(np.load(root/'geometry'/'people'/(x['key']+'.npz'))['materials']).index('skin')
   m=owner.material_slots[slot].material.node_tree
   f0,f1,f2,f3=WINDOWS[int(k)]
   w=np.array([m.animation_data.action.fcurves[0].evaluate(f) for f in range(1,1441)])
   assert w[:f0].max()<1.e-5 and w[f1-1:f2].min()>.99999 and w[f3-1:].max()<1.e-5
sp=bpy.data.objects['Running water • seven falls']
assert sp.data==bpy.data.objects['Spray • cast water from hands, kicks and slide lips'].data
assert sp.modifiers[0].node_group!=bpy.data.objects['Spray • cast water from hands, kicks and slide lips'].modifiers[0].node_group
water=bpy.data.objects['Running water • yielding crests']
assert len(water.data.vertices)==24948
assert len(water.data.shape_keys.key_blocks)==5
assert len(water.data.shape_keys.animation_data.action.fcurves)==4
sea=bpy.data.objects['Seawater • capillary ripples and gravity waves']
assert 'Breaker' in sea.data.attributes and 'Jet chop' in sea.data.attributes
assert 'Capillary' in bpy.data.objects['Spray • cast water from hands, kicks and slide lips'].data.attributes
assert all(i in bpy.data.node_groups for i in ('Tailoring • upper gallery','Portrait • gallery light','Passementerie • cotton, velvet, gold thread'))
for grp in ['Tailoring • upper gallery','Portrait • gallery light','Passementerie • cotton, velvet, gold thread']:
 f0=bpy.data.node_groups[grp].animation_data.action.fcurves[0]
 assert f0.evaluate(1)==f0.evaluate(450)==f0.evaluate(451)==0. and f0.evaluate(452)==f0.evaluate(1440)==1.
print('Verified 24 costume and portrait meshes, seven flowing slides and the capillary film',flush=True)
pieces={**ROLES,'Overarm':('overarm  ·  242','bm05',242,505,519,588,604)}
def validate_actor(role):
 name,key,seed,a,b,c,d=pieces[role]
 actor=bpy.data.objects[name]
 extra=bpy.data.objects[role+' • hair and beads']
 assert len(extra.data.materials)==5
 assert len(extra.vertex_groups)==25 and actor.parent==extra.parent==next(m for m in extra.modifiers if m.type=='ARMATURE').object
 assert all(extra.name in view.objects for view in bpy.data.scenes)
 p=root/'geometry'/'close'/('sweep.npz' if role=='Overarm' else 'swept_'+key+'.npz')
 q=np.load(p)
 assert len(extra.data.vertices)==len(q['v']) and len(extra.data.polygons)==len(q['f'])
 assert actor.material_slots[0].link=='OBJECT'
 t=actor.material_slots[0].material.node_tree
 s=next(n for n in t.nodes if n.type=='MIX_SHADER')
 ix=t.animation_data.action.fcurves[0]
 w=np.array([ix.evaluate(x) for x in range(1,1441)])
 assert len(ix.keyframe_points)==5 and w[:a].max()<1e-5 and w[d-1:].max()<1e-5 and w[b-1:c].min()>.99999
 assert min(w)>-.00001 and max(w)<1.00001
 for c0 in extra.animation_data.action.fcurves:
  assert all((c0.evaluate(x)>.5)==(not a<=x<=d) for x in range(1,1441))
 print('Checked',role,name,len(q['v']),'vertices',len(q['f']),'triangles',a,b,c,d,flush=True)
 return (extra,s.inputs[0])
states={k:validate_actor(k) for k in pieces}

from variety import lineup,passes
from shoreflight import flight
import breakwater
rec={**json.loads((NEAR/'extras.json').read_text()),**json.loads((NEAR/'sundry.json').read_text())}
assert len(rec)==len(passes)+len(lineup)==52
for k,(a,b,c,d4) in {**passes,**lineup}.items():
 d=rec[str(k)]
 actor=bpy.data.objects[d['name']]
 ob=bpy.data.objects['Sea bathing • '+str(k)]
 assert ob.parent==actor.parent==next(m for m in ob.modifiers if m.type=='ARMATURE').object
 assert len(ob.vertex_groups)==len(actor.vertex_groups)==25
 assert len(ob.data.vertices)==d['verts'] and len(ob.data.polygons)==d['tris']
 assert all(ob.name in s.objects for s in bpy.data.scenes)
 slot=list(np.load(root/'geometry'/'people'/(d['key']+'.npz'))['materials']).index('skin')
 m=actor.material_slots[slot].material.node_tree
 w=np.array([m.animation_data.action.fcurves[0].evaluate(f) for f in range(1,1441)])
 assert w[:a].max()<1.e-5 and w[b-1:c].min()>.99999 and w[d4-1:].max()<1.e-5
 assert str(k) not in ward
 ward[str(k)]=ob,(a,d4 if d4<1420 else 1443)
grasp=bpy.data.node_groups['Loaded rings • finger release'].animation_data.action.fcurves[0]
assert grasp.evaluate(592)==1.0 and grasp.evaluate(599)==0.
for i in range(4):
 a,b=flight(i)
 o=bpy.data.objects['Western gull • %02d'%(i+1)]
 assert len(o.data.shape_keys.key_blocks)==19
 ward['gull'+str(i)]=o,(a,b)
assert len(bpy.data.objects['Pacific • ocean swell breaking toward shore'].data.shape_keys.key_blocks)==13
assert breakwater.PASS in sc.objects[breakwater.VEIL].data.attributes
print('Checked 52 rig pairs, 4 gulls, swell, grip and slide controls',flush=True)
print('Contents',len(bpy.data.scenes),len(sc.objects),len(bpy.data.objects),len(bpy.data.actions),flush=True)
assert len(bpy.data.scenes)==5 and not bpy.data.libraries and len(sc.objects)==2607
assert len(bpy.data.objects)==2731 and len(bpy.data.actions)>=3275
assert len(sc.timeline_markers)==11 and sc.render.fps==24 and sc.render.fps_base==1 and len(sc.sequence_editor.strips)==2
assert all((s.frame_final_start,s.frame_final_end,s.volume,s.mute)==(1,1441,1.,False) for s in sc.sequence_editor.strips)
assert all(q.use_fake_user and q.frame_current==q.frame_start==q.frame_end and q.camera.name.startswith('Study') for q in bpy.data.scenes if q!=sc)
assert all(s.packed_file and s.filepath.startswith('//Packed/') for s in bpy.data.sounds)
for so in bpy.data.sounds:
 p=root/'sound'/'tracks'/'edit'/Path(so.filepath).name
 assert p.stat().st_size==so.packed_file.size
 assert sha256(p.read_bytes()).digest()==sha256(so.packed_file.data).digest()
 print('Packed sound agrees with WAV',so.name,so.packed_file.size,flush=True)
assert sc.render.engine=='CYCLES' and sc.cycles.samples==144 and sc.render.resolution_x==3840 and sc.render.resolution_y==2160
assert sum(1 for i in bpy.data.images if i.users and i.source=='FILE' and i.packed_file and i.filepath.startswith('//Packed/'))==109
assert not sc.render.use_sequencer and sc.frame_start==1 and sc.frame_end==1440
assert all(t.as_string().strip() for t in bpy.data.texts)
assert any('The Video Sequencer contains' in t.as_string() and 'CLOSE VIEWS' in t.as_string() for t in bpy.data.texts)
assert bpy.data.texts['Film brief'].as_string().strip()==(root.parent/'outputs'/'Sutro-Baths-prompt.md').read_text().strip()
print('Readme and film brief in the file',flush=True)
for f in [1,232,288,289,314,336,414,422,432,433,450,451,452,453,456,470,493,504,505,517,524,556,568,576,577,583,599,604,605,663,664,720,721,723,724,725,727,735,743,766,801,802,815,824,838,849,850,852,864,865,883,916,930,941,950,952,965,1056,1076,1087,1134,1152,1210,1214,1256,1293,1440]:
 sc.frame_set(f)
 v=ref[f-1]
 eye=sc.camera
 q=(Matrix.Rotation(-math.radians(v[3]),3,'Z')@Matrix.Rotation(math.radians(v[4]+90),3,'X')@Matrix.Rotation(math.radians(v[5]),3,'Z')).to_quaternion()
 assert abs(eye.rotation_quaternion.dot(q))>.999999 and np.allclose(eye.location,v[:3])
 assert abs(eye.data.dof.focus_distance-v[7])<.0001 and abs(eye.data.lens-v[6])<.0001
 active={}
 for ob,(start,finish) in ward.values():
  assert ob.hide_viewport==ob.hide_render==(not start<=f<=finish)
 assert sp.hide_render==sp.hide_viewport==water.hide_render==water.hide_viewport==(f<452)
 for role,(e,skin) in states.items():
  a,b,c,d=pieces[role][-4:]
  assert e.hide_render==e.hide_viewport==(not a<=f<=d)
  if f<=a or f>=d:assert skin.default_value<.00001
  if b<=f<=c:assert skin.default_value>.99999
  if not e.hide_render:active[role]=round(skin.default_value,3)
 print('Frame',f,'detail',active,'focus',round(eye.data.dof.focus_distance,4),flush=True)
sc.frame_set(1)
if not check:
 bpy.context.preferences.filepaths.save_version=0
 assert origin!=dest and not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False,compress=True)
print('Checked',len(sc.objects),'objects',len(bpy.data.actions),'actions',sc.frame_current,flush=True)
