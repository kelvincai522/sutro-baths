"""Verify the updated moving camera and the foreground performances in the portable scene."""
from pathlib import Path
import bpy,os,sys,math,json,numpy as np
from mathutils import Matrix
from hashlib import sha256
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:]
check='check' in args
src=(args[args.index('src')+1] if 'src' in args else ('ALDER.blend' if check else 'POND.blend'))
origin=root/'scene'/src
dest=root/'scene'/(args[args.index('out')+1] if 'out' in args else 'ALDER.blend')
import boweye
ref=boweye.path()
bpy.ops.wm.open_mainfile(filepath=str(origin),load_ui=True,use_scripts=False)
sc=bpy.context.scene
from castdetails import ROLES
from cabinet import WINDOWS,NEAR
import unfurl,sunpeople as sun
from fitted import reads
early=True
import morningstage,trail,windline,entry443b,spindrift
import sunshine,firstboard,shallows
import signallead,alongbrass,spraydetail,toboggan,downrush,reply
import settle as pensive,patella,slowpull,slowlane,salute2 as salute
import swanfall,highsun,dilation,suite
from onlookers import actor as board_actor
from hydraulics import native
import landings,riderweight,againstlight
source_id=args[args.index('run')+1] if 'run' in args else 'flap'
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
from impact import native as entry,tinges
from pummel import light as reflected,weave
import catchturn,winding,firstresponse,belay,perch
take=args[args.index('event')+1] if 'event' in args else 'ribbon'
from inlet import native as strand,sculls,jersey
import plunge,ebb,firstranks
from rushing import both
import passing,turning,lacing,footboard
rehearse='rehearse' in args
if not rehearse:import doubleride
run='salt'
water='wet' if rehearse else 'copper'
chamber=root/'rushing'/'cache'/(water+'-sound')
from whitecap import native as longpool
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
import paddling,undertow,aeration
waterpass=[('Distant bathers',undertow,()),('Hands',paddling,()),('Air migrating from the skin',aeration,('pond',))]
if not check and src=='DELTA.blend':
 # Give wet detail and cloth their own carrier attributes even on shared background doubles.
 players=[o for k in undertow.NAMES for o in undertow._objects(sc,k)]
 players.extend(sc.objects[n] for n,_,_ in paddling.PARTS)
 for carrier in players:
  if carrier.data.users>1:
   mesh=carrier.data
   print('Individual gestures',carrier.name,mesh.name,mesh.users,flush=True)
   carrier.data=mesh.copy()
   assert carrier.data.users==1 and len(carrier.data.vertices)==len(mesh.vertices)
   assert list(carrier.data.materials)==list(mesh.materials)
import newreach,turnstroke,turnheads,gathering,arrival,springline
import gentleman,encounter,leafage,bristles,fibreline,pearlset,warmth,tresses,balancing
living=[
 ('Breath on the right',newreach,()),
 ('Spray at the left catch',turnstroke,('drift',)),
 ('Three gestures on the deck',turnheads,()),
 ('Two walkers and their skirts',gathering,()),
 ('Speaking and turning',arrival,()),
 ('In the air',springline,()),
 ('Gesture at the clock',gentleman,()),
 ('Four faces at the clock',encounter,()),
 ('Palm fronds',leafage,()),
 ('Felt and feathers',bristles,()),
 ('Whiskers',fibreline,()),
 ('Pearl drops',pearlset,()),
 ('Complexion',warmth,()),
 ('At the nape',tresses,()),
 ('At the guard chair',balancing,())]
if not check:
 # These carriers can be linked to other costumes in a full house.
 for provider,identifiers in [(gathering,gathering._CAST),(balancing.B,balancing._END)]:
  for number in identifiers:
   for obj in provider._objects(sc,number):
    if obj.data.users>1:
     old=obj.data
     obj.data=old.copy()
     print('Private costume',obj.name,old.name,flush=True)
     assert obj.data.users==1 and len(obj.data.vertices)==len(old.vertices)
     assert list(obj.data.materials)==list(old.materials)
 for label,module,params in living:update(label,module.apply,*params)
 note=next(t for t in bpy.data.texts if t.name.startswith('READ ME'))
 note.write("""
ACROSS THE DECK AND INTO THE GALLERY

Frame 155   Two women walk abreast. The hems and the piping follow
            their knees as their feet take turns carrying their weight.
Frame 167   On the open deck a bather brushes his collar.
Frame 174   A man on the far side rubs his ear as another answers
            a friend. In the long bath the right hand enters the water.
Frame 193   The woman by the slide turns and leans on the handrail.
Frame 198   The swimmer lowers his head and takes a longer stroke.

The near swimmer has a separate field of short waves and bubbles on
frames 146–213. Look in Right-hand breath • inward sweep for the jets
and projecting sheets. Their paths were calculated from the motion of
the swimmer. Reposing him leaves the water at its original timing.

Frame 406   At the top of his dive, the swimmer gathers his hands and
            reaches forward. The shoulder and wool follow the motion.

Frame 965   The man in the hat gestures and his companion turns.
Frame 976   Look at the hat brims, hair, whiskers and pearl earrings.
Frame 992   The palms stand behind the gathering, against the glass.
Frame 1012  Look down at the bathers balanced on the divider.

Gesture and facial controls are in the armatures. The costume details
are animated with modifiers, stored point attributes and keyed inputs.
The entire minute can play without running a Python script.
""")
 sc.frame_set(1);bpy.context.view_layer.update()
assert 'ACROSS THE DECK AND INTO THE GALLERY' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
for label,module,params in living:update(label,module.verify,*params)
assert 'AT THE WATERLINE' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
for label,module,params in waterpass:update(label,module.verify,*params)
assert 'SWIMMERS AND SPECTATORS' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
for label,module,params in passes_delta:update(label,module.verify,*params)
assert 'PAST THE CLOCK' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
print('At the clock',turning.verify(sc),flush=True)
print('At the guard chair',footboard.verify(sc),flush=True)
print('Along the divider',passing.verify(sc),flush=True)
print('Guard costume',lacing.verify(sc),flush=True)
if not rehearse:print('Western pair',doubleride.verify(sc),flush=True)
print('Water on the western chutes',both.verify(sc,water,full=check),flush=True)
assert 'FROM THE SOUTH GALLERY' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
assert len(firstranks.SUBJECTS)==19
for k in (441,442):
 assert 'The first two jumps' in sc.objects['Jump into the plunge  ·  '+str(k)]
assert sculls.verify(sc)>78000
print('First jumps and cloth',strand.verify(sc,run),jersey.verify(sc),flush=True)
assert 'THE FLYING RINGS' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
assert winding.GROUP in sc.objects[catchturn.BODY].modifiers
assert winding.GROUP in sc.objects[catchturn.DETAIL].modifiers
assert perch.SEAT in sc.objects[perch.FIGURE[445]].modifiers
print('Springboard',tinges.validate(sc),entry.verify(sc,take),flush=True)
print('Two rings',belay.verify(sc),reflected.verify(sc),flush=True)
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
assert 'THE HIGH BOARD' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
assert all(l.is_valid for l in bpy.data.node_groups[dilation.SUPPORT].links)
for k in dilation.TARGETS:
 o=board_actor(sc,k)
 assert o.modifiers['Surface stretch'].node_group==bpy.data.node_groups[dilation.SUPPORT]
 assert o.data.attributes[dilation.REST].domain=='FACE' and 'Knitted cloth and skin' in o
assert len(bpy.data.sounds)==2
pool=sc.objects[trail.WATER]
assert trail.LAYER in pool.modifiers
assert 'Paired pull' in pool
for k in (445,546):
 for typ in ('figure','stitches'):
  assert 'Seated weight • '+typ+' '+str(k) in bpy.data.node_groups
assert shallows.TITLE in pool.modifiers and shallows.BANK in pool.data.attributes
assert len(sc.objects[alongbrass.WATER].data.vertices)==alongbrass.COUNT
assert alongbrass.PASS in sc.objects[alongbrass.WATER].modifiers
assert all(e.is_valid for e in sc.objects[alongbrass.WATER].modifiers[alongbrass.PASS].node_group.links)
for k in (79,83,449):
 assert 'Jersey • gathering '+str(k) in bpy.data.node_groups
 assert 'Portrait modeling • '+str(k) in bpy.data.node_groups
for k in reply.selection:
 assert 'Face • conversation '+str(k) in bpy.data.node_groups
for k in ('fold','unroll','oppose'):
 assert 'Right hand • '+k in bpy.data.node_groups
for name in ('north','warm','three','four'):
 subset=[o for o in sc.objects if o.name.startswith('Drops and bubbles • '+name+'   ')]
 assert len(subset)>8 and all('Water parcel' in o.data.attributes for o in subset)
 assert all(o.modifiers[0].node_group.name==(north.MIST if name=='north' else 'Spindrift • at the lip') for o in subset)
print('Verified the sculling, seated rides, displaced water and five speaking roles.',flush=True)
assert entry443b.MOTION in pool.modifiers
assert spindrift.WET in bpy.data.materials
assert trail.INDEX in pool.data.attributes
for nm in [entry443b.MOTION,trail.LAYER]:
 assert all(l.is_valid for l in pool.modifiers[nm].node_group.links)
assert all(('Portrait modeling • '+str(k)) in bpy.data.node_groups for k in sun.firstface)
for k in (54,242,479,481,445,531,543):
 assert 'Jersey • gathering '+str(k) in bpy.data.node_groups
first_dive=sc.objects['Approach • water cast off at takeoff']
assert len(first_dive.data.shape_keys.key_blocks)==49
assert len(first_dive.data.vertices)==6500
print('Confirmed early strokes, portraits, towels and impact',flush=True)
assert unfurl.VIS in sc.objects[unfurl.TOWELS].modifiers
assert unfurl.DAMP in sc.objects[unfurl.TOWELS].data.attributes
assert unfurl.BUNCH in sc.objects[unfurl.TOWELS].data.shape_keys.key_blocks
for v in (610,611,620,621,345,346,540,541,542,543):
 assert 'Jersey • gathering '+str(v) in bpy.data.node_groups
for k in (556,557,558,559,560,444,581,582,583,584):
 g=bpy.data.node_groups['Jersey • gathering '+str(k)]
 c=g.animation_data.action.fcurves[0]
 assert c.evaluate(721)==(0. if k==444 else 1.) and c.evaluate(767)==1.
 print('Swan dive',k,'tension',flush=True)
import releasewater,sills
assert releasewater.PASS in sc.objects[releasewater.BED].modifiers
assert sum(a.name.startswith(releasewater.BANK) for a in sc.objects[releasewater.BED].data.attributes)==79
assert len(sc.objects[sills.booth].data.polygons)==32550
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
ward['bead']=sc.objects[sills.booth],((1,449),(725,1443))
ward['first dive']=first_dive,(386,434)
for u,v in ((548,648),(480,333)):
 ob=sc.objects['Bather • Creased bathing towel '+str(u)]
 assert len(ob.data.vertices)==27840
 assert len(ob.data.shape_keys.key_blocks)==3 and all(ob.name in w.objects for w in bpy.data.scenes)
 ward['towel '+str(u)]=(ob,(1,v))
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
rec=reads()
assert len(rec)==105
many={**passes,**lineup,**sun.last}
if early:many.update(sun.early)
assert len(many)==(105 if early else 65)
def second(k,a,b,c,d):
 if k in sun.early:return ((1,int(d)),)
 hot=() if not early or k not in sun.secondary else ((1,583 if k in range(539,545) else 497),) if a>=880 else ((1,int(d)),)
 m=(int(a),int(d) if d<1420 else 1443)
 return (*hot,m)
for k,(a,b,c,d4) in many.items():
 d=rec[k]
 actor=bpy.data.objects[d['name']]
 ob=bpy.data.objects['Sea bathing • '+str(k)]
 assert ob.parent==actor.parent==next(m for m in ob.modifiers if m.type=='ARMATURE').object
 assert len(ob.vertex_groups)==len(actor.vertex_groups)==25
 assert len(ob.data.vertices)==d['verts'] and len(ob.data.polygons)==d['tris']
 assert all(ob.name in s.objects for s in bpy.data.scenes)
 slot=list(np.load(root/'geometry'/'people'/(d['key']+'.npz'))['materials']).index('skin')
 m=actor.material_slots[slot].material.node_tree
 mix=next(n for n in m.nodes if n.type=='MIX_SHADER')
 fc=m.animation_data.action.fcurves.find(mix.inputs[0].path_from_id('default_value'))
 w=np.array([fc.evaluate(f) for f in range(1,1441)])
 win=second(k,a,b,c,d4)
 if early and k in sun.secondary and a>=880:
  fade=win[0][1]
  assert w[:fade-56].min()>.99999 and w[fade-1:a].max()<.0001,('fade',k,a,fade)
 elif early and (k in sun.secondary or k in sun.early):
  assert w[0]>.99999,('first',k,a)
 else:assert w[:int(a)].max()<.0001,('late',k,a,w[:int(a)].max())
 assert w[int(b)-1:int(c)].min()>.99999,(k,b,c)
 if d4<=1440:assert w[int(d4)-1:].max()<.0001,(k,d4)
 assert str(k) not in ward
 for fc in ob.animation_data.action.fcurves:
  if fc.data_path in ('hide_render','hide_viewport'):
   assert all((fc.evaluate(f)>.5)==(not any(x<=f<=y for x,y in win)) for f in range(1,1441)),(k,fc.data_path,win)
 ward[str(k)]=ob,win
for k in sun.last:assert 'Portrait modeling • '+str(k) in bpy.data.node_groups
grasp=bpy.data.node_groups['Loaded rings • finger release'].animation_data.action.fcurves[0]
assert grasp.evaluate(592)==1.0 and grasp.evaluate(599)==0.
for i in range(4):
 a,b=flight(i)
 o=bpy.data.objects['Western gull • %02d'%(i+1)]
 assert len(o.data.shape_keys.key_blocks)==19
 ward['gull'+str(i)]=o,((a,b),windline.interval(i)) if i<2 else (a,b)
assert len(bpy.data.objects['Pacific • ocean swell breaking toward shore'].data.shape_keys.key_blocks)==13
assert breakwater.PASS in sc.objects[breakwater.VEIL].data.attributes
print('Checked',len(many),'rig pairs, 4 gulls, swell, grip and slide controls',flush=True)
print('Contents',len(bpy.data.scenes),len(sc.objects),len(bpy.data.objects),len(bpy.data.actions),flush=True)
assert len(bpy.data.scenes)==5 and not bpy.data.libraries and len(sc.objects)==3309
assert len(bpy.data.objects)==3433 and len(bpy.data.actions)>=3275
assert len(sc.timeline_markers)==11 and sc.render.fps==24 and sc.render.fps_base==1 and len(sc.sequence_editor.strips)==2
assert all((s.frame_final_start,s.frame_final_end,s.volume,s.mute)==(1,1441,1.,False) for s in sc.sequence_editor.strips)
assert all(q.use_fake_user and q.frame_current==q.frame_start==q.frame_end and q.camera.name.startswith('Study') for q in bpy.data.scenes if q!=sc)
assert all(s.packed_file and s.filepath.startswith('//Packed/') for s in bpy.data.sounds)
for so in bpy.data.sounds:
 p=chamber/Path(so.filepath).name
 assert p.stat().st_size==so.packed_file.size
 assert sha256(p.read_bytes()).digest()==sha256(so.packed_file.data).digest()
 print('Packed sound agrees with WAV',so.name,so.packed_file.size,flush=True)
assert sc.render.engine=='CYCLES' and sc.cycles.samples==144 and sc.render.resolution_x==3840 and sc.render.resolution_y==2160
assert sum(1 for i in bpy.data.images if i.users and i.source=='FILE' and i.packed_file and i.filepath.startswith('//Packed/'))==124
assert not sc.render.use_sequencer and sc.frame_start==1 and sc.frame_end==1440
assert all(t.as_string().strip() for t in bpy.data.texts)
assert any('The Video Sequencer contains' in t.as_string() and 'CLOSE VIEWS' in t.as_string() for t in bpy.data.texts)
assert bpy.data.texts['Film brief'].as_string().strip()==(root.parent/'outputs'/'Sutro-Baths-prompt.md').read_text().strip()
print('Readme and film brief in the file',flush=True)
for f in [1,46,67,180,232,288,289,314,336,350,351,386,404,414,422,432,433,434,435,449,450,451,452,453,456,470,493,504,505,517,524,556,568,576,577,583,599,604,605,610,614,615,620,629,640,647,663,664,672,673,681,684,693,701,714,720,721,723,724,725,727,735,743,748,750,751,766,783,790,801,802,805,810,811,812,815,824,831,833,838,841,842,843,846,849,850,852,864,865,883,916,930,937,941,948,949,950,952,965,1056,1076,1087,1134,1152,1210,1214,1256,1293,1440]:
 sc.frame_set(f)
 assert sc.objects['Pacific • ocean swell breaking toward shore'].hide_render==(474<f<1041)
 v=ref[f-1]
 eye=sc.camera
 q=(Matrix.Rotation(-math.radians(v[3]),3,'Z')@Matrix.Rotation(math.radians(v[4]+90),3,'X')@Matrix.Rotation(math.radians(v[5]),3,'Z')).to_quaternion()
 assert abs(eye.rotation_quaternion.dot(q))>.999999 and np.allclose(eye.location,v[:3])
 assert abs(eye.data.dof.focus_distance-v[7])<.0001 and abs(eye.data.lens-v[6])<.0001
 active={}
 for name,(ob,span) in ward.items():
  slots=span if isinstance(span[0],tuple) else (span,)
  assert ob.hide_viewport==ob.hide_render==(not any(start<=f<=finish for start,finish in slots)),(name,f,slots,ob.hide_render)
 assert sp.hide_render==sp.hide_viewport==water.hide_render==water.hide_viewport==(f<452)
 for role,(e,skin) in states.items():
  a,b,c,d=pieces[role][-4:]
  assert e.hide_render==e.hide_viewport==(not a<=f<=d)
  if f<=a or f>=d:assert skin.default_value<.00001
  if b<=f<=c:assert skin.default_value>.99999
  if not e.hide_render:active[role]=round(skin.default_value,3)
 print('Frame',f,'detail',active,'focus',round(eye.data.dof.focus_distance,4),flush=True)
sc.frame_set(1)
if not check and 'trial' not in args:
 bpy.context.preferences.filepaths.save_version=0
 assert origin!=dest and not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False,compress=True)
if check and 'mixdown' in args:
 suite.sounddir=chamber
 for layer in bpy.context.view_layer.layer_collection.children:
  layer.exclude=True
 bpy.context.view_layer.update()
 suite.mixdown(False)
print('Checked',len(sc.objects),'objects',len(bpy.data.actions),'actions',sc.frame_current,flush=True)
