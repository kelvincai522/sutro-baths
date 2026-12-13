"""Pack both contact events and carry over their exposure timing."""
from pathlib import Path
import json,hashlib
import numpy as np,bpy
from impact import native as film
import spindrift as sd
ROOT=Path(__file__).resolve().parent/'banks'
SCHEDULE={'cove':(44,85),'launch':(177,225)}
MIST='Shoreward and west • air and spray'
CLOUD='Drops and bubbles • '
SURGE='Sheet • '
def prefix(tag):
 return 'Flow • '+tag
def sheet(sc,tag,f):
 return sc.objects.get(SURGE+tag+'   %04d'%f)
def drops(sc,tag,f):
 return sc.objects.get(CLOUD+tag+'   %04d'%f)
def fit(tag,src):
 original=next(a for a in bpy.data.images if a.name.startswith(prefix(tag)))
 name=original.name
 p=src/'pool.exr'
 g=bpy.data.images.load(str(p),check_existing=False)
 print('Brine',tag,tuple(original.size),tuple(g.size),original.users,flush=True)
 assert np.isclose(g.size[0]/original.size[0],g.size[1]/original.size[1])
 g.colorspace_settings.name='Non-Color'
 g.alpha_mode='CHANNEL_PACKED';g.use_half_precision=True
 g['Interaction']='Displacement, white water and turbulent surface area'
 g.pack()
 full='//Packed/Jump and return • '+tag+'.exr'
 for z in g.packed_files:z.filepath=full
 g.filepath_raw=full
 original.user_remap(g)
 bpy.data.images.remove(original)
 g.name=name
 assert g.users>0 and g.packed_file and g.packed_file.size==p.stat().st_size
def apply(sc,take):
 assert MIST not in bpy.data.node_groups
 if film.MIST not in bpy.data.node_groups:
  foam=film.spray()
 else:
  foam=bpy.data.node_groups[film.MIST].copy()
 foam.name=MIST
 tally={}
 for tag,(start,end) in SCHEDULE.items():
  src=ROOT/take/tag
  fit(tag,src)
  count=np.zeros(4,dtype=int)
  for f in range(start,end+1):
   with np.load(src/('%04d.npz'%f)) as d:
    skin=sheet(sc,tag,f)
    assert bool(skin)==(f>start)
    if skin:
     count[:2]+=film.fitSheet(skin,d)
    pts,n=film.fitDrops(drops(sc,tag,f),d['grains'],foam)
    count[2:]+=(pts,1)
  tally[tag]=count.tolist()
 return tally
def verify(sc,take):
 for tag,(start,end) in SCHEDULE.items():
  base=ROOT/take/tag
  img=next(a for a in bpy.data.images if a.name.startswith(prefix(tag)))
  assert img.colorspace_settings.name=='Non-Color' and img.packed_file
  assert hashlib.sha256(img.packed_file.data).digest()==hashlib.sha256((base/'pool.exr').read_bytes()).digest()
  assert all(l.is_valid for l in bpy.data.node_groups[MIST].links)
  err=0.
  counts=0
  for f in range(start,end+1):
   with np.load(base/('%04d.npz'%f)) as d:
    for i,o in enumerate((sheet(sc,tag,f),drops(sc,tag,f))):
     if not o:
      assert f==start and not i
      continue
     me=o.data
     if i:
      assert o.modifiers[0].node_group.name==MIST
      grains=d['grains']
      p,v=grains[:,:3],grains[:,3:6]
      assert np.array_equal(sd._read(me.attributes['bead'].data,'value',1).ravel(),grains[:,6])
     else:
      p,v=d['p'],d['u']
      assert len(me.polygons)==len(d['j'])
     assert np.array_equal(sd._read(me.vertices),p)
     err=max(err,np.abs(sd._read(me.shape_keys.key_blocks['Flow'].data)-p-v/24.).max())
     counts+=1
  assert err<1.e-5
  print(tag,counts,'timed meshes. Peak position error microns',round(float(err)*1e6,4),flush=True)
 return True
