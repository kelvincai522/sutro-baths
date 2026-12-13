"""Subset for the opening rail and first jump."""
import bpy, sys, numpy as np, json
from pathlib import Path
here=Path.cwd();sw=here/'frontwatch';sys.path[:0]=[str(here),str(sw)]
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
import perch as P
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=24;s.frame_end=1440
actors={441,485,*range(486,496),496,497,513,511}
who={q['seed']:q['name'] for tag in ('sun','action') for q in json.load(open('geometry/perf/'+tag+'.json'))['people'] if q['seed'] in actors}
cam='Tide • continuous tour'
sky='Maritime sky • cool fill'
with bpy.data.libraries.load(str(here/'scene'/'TOWER.blend'),link=False) as (a,b):
    want=[*who.values(),*['Sea bathing • '+str(k) for k in who],cam,'Pacific • afternoon']
    stuff=('Handrails and access steps','Raised walkways •','Deck • redwood benches','Rental towels •','Springboard 1 •')
    b.objects=[n for n in a.objects if n in want or n.startswith(stuff)]
    b.worlds=[sky]
for o in b.objects:s.collection.objects.link(o)
for n in who.values():
 o=s.objects[n].parent
 if o.name not in s.objects:s.collection.objects.link(o)
s.camera=s.objects[cam];s.world=b.worlds[0]
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
for it in bpy.data.images:
 if it.packed_file:
  it.filepath_raw='//Packed/'+Path(it.filepath).name
  for a in it.packed_files:a.filepath=it.filepath
def proj(p):
 u,v,z=world_to_camera_view(s,s.camera,p);return round(u*3840.),round(2160.*(1.-v))
def diagnostics(o):
 print('mesh',o.name,len(o.data.vertices),o.data.users,[m.name for m in o.modifiers])
 print('mats:',[q.material.name if q.material else '' for q in o.material_slots])
 print('attrs:',[q.name for q in o.data.attributes if not q.name.startswith('.')])
 if o.data.shape_keys:print('shapes:',[q.name for q in o.data.shape_keys.key_blocks])
s.frame_set(1)
for k,n in who.items():
 b=s.objects[n]; a=b.parent;h=a.matrix_world@a.pose.bones['Head'].head
 print('POSE',k,*proj(h),*(round(i,3) for i in h),f'{a.scale[0]:.3f}',len(a.animation_data.action.fcurves),flush=True)
 diagnostics(b)
 if 'Sea bathing • '+str(k) in s.objects:diagnostics(s.objects['Sea bathing • '+str(k)])
 print('rot',a.rotation_euler[:],a.rotation_quaternion[:],a.location[:],a.scale[:])
 spans={}
 for c in a.animation_data.action.fcurves:
  x=P._keys(c);f=x[:,0]; i=np.searchsorted(f,96.)
  key=c.data_path+' '+str(c.array_index)
  if np.min(f)<.99: print('early',key,f[0])
  if not i or i==len(x):pair='constant'
  elif f[i]==96.:pair='96'
  elif x[i-1,1]==x[i,1]:pair='constant'
  else:pair=f'{x[i-1,0]} to {x[i,0]}'
  spans.setdefault(pair,[]).append(key)
 for z,t in spans.items():
  if z not in ('constant','96'):print('Over 96',z,t)
 print('motion', {n:len(x) for n,x in spans.items()},flush=True)
for ob in s.objects:
 if ob.name.startswith(stuff):print('FIX',ob.name,len(ob.data.vertices))
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(sw/'main.blend'),compress=False)
