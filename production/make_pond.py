"""Incorporate the extra underwater take in the editable hall and check the full file."""
from pathlib import Path
root=Path(__file__).resolve().parent
s=(root/'delta.py').read_text()
s=s.replace("'DELTA.blend' if check else 'TOWER.blend'","'POND.blend' if check else 'DELTA.blend'")
s=s.replace("else 'DELTA.blend')\nimport boweye","else 'POND.blend')\nimport boweye")
a=s.index("if not check:\n for label,module,params in passes_delta:")
b=s.index("assert 'SWIMMERS AND SPECTATORS'",a)
s=s[:a]+'''import paddling,undertow,aeration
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
if not check:
 for label,module,params in waterpass:update(label,module.apply,*params)
 note=next(t for t in bpy.data.texts if t.name.startswith('READ ME'))
 note.write("""
AT THE WATERLINE

Look below the swimmer's outstretched hand. Beyond it a pair of
bathers tread water on different rhythms. The hand changes shape
during the catch, and a separate trail of air follows each new entry.

Frame 448   The waterline crosses the lens.
Frame 454   The far fingers have just cut the surface.
Frame 461   Air works its way up behind the hand and foot.
Frame 474   The other hand returns to the water.

The animation follows the same camera from frame 1. On frames
433–504, two packed EXR maps carry the positions, sizes and motion
of the air pockets. Look for the last modifier on the object called
In suspension • microbubbles and shearing trails. Larger bubbles
flatten and tilt as they rise. The underwater performances are keyed.
The effects follow these poses and will keep their original timing
if you move the figures.
""")
 sc.frame_set(1);bpy.context.view_layer.update()
assert 'AT THE WATERLINE' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
for label,module,params in waterpass:update(label,module.verify,*params)
'''+s[b:]
s=s.replace("==121\n","==123\n")
assert "src=(args" in s and "else 'POND.blend')\nimport boweye" in s and "==123\n" in s
(root/'pond.py').write_text(s)
