"""Pack the three change to the overarm strokes into native geometry and the shared tank."""
import math,json,numpy as np,bpy
from pathlib import Path
from types import SimpleNamespace
import spindrift as sd,trail,dropskin
D=Path(__file__).resolve().parent.parent/'salute'
HOLD='Right-hand breath • inward sweep'
SHEET='Outside elbow • '
DROPS='Across the wrist • '
SOURCE='Sheet • high   0855'
KEY='Across the current '
NUMBERS=(252,)
def patch(pool,key,src):
 import splash as s
 meta=json.loads((src/'event.json').read_text())
 c=SimpleNamespace(**meta,root=src,ss=math.sin(meta['angle']),sc=math.cos(meta['angle']))
 assert c.name==KEY+str(key)
 s.flippatch(pool,c)
 g=pool.modifiers[-1].node_group
 # In a shared basin a new wake must not reset either the foam or
 # microfacet variation from the other swimmers in the same patch.
 touched=[]
 for n in list(g.nodes):
  if n.bl_idname!='GeometryNodeStoreNamedAttribute':continue
  label=n.inputs['Name'].default_value
  if label not in ('wash','chop'):continue
  x,y=(-39,-689 if label=='wash' else -983)
  val=n.inputs['Value']
  source=val.links[0].from_socket
  prior=s.named(g,label,x,y)
  free=s.calc(g,'SUBTRACT',1.,prior,x=x+239,y=y-82)
  value=s.calc(g,'MULTIPLY_ADD',free,source,prior,x=x+497,y=y)
  value.node.label='New coverage with previous '+label
  value.node.use_clamp=True
  g.links.new(value,val)
  touched.append(label)
 assert sorted(touched)==['chop','wash']
 img=next(i for i in bpy.data.images if i.name.startswith('Flow • '+c.name+'  |'))
 img.alpha_mode='CHANNEL_PACKED';img.use_half_precision=True
 img['Channels']='Height in metres, air and disturbance beside the moving arms.'
 img.pack()
 file='//Packed/Hands on the first breath '+str(key)+'.exr'
 for pf in img.packed_files:pf.filepath=file
 img.filepath_raw=file
 assert img.packed_file and img.packed_file.size==(src/'interaction.exr').stat().st_size
 return img
def apply(sc,take):
 import splash as s
 root=D/'banks'/take
 pool=sc.objects[trail.WATER]
 reference=sc.objects[SOURCE]
 parent=reference.users_collection[0]
 assert HOLD not in bpy.data.collections
 collection=bpy.data.collections.new(HOLD)
 parent.children.link(collection)
 group=dropskin.spray(HOLD,True)
 for k in NUMBERS:patch(pool,k,root/f'bow{k}')
 for f in range(146,214):
  with np.load(root/f'{f:04d}.npz') as data:
   p,u,j,a,w,cloud=[data[i] for i in ('p','u','j','air','weight','grains')]
  sheet=s.new_mesh(SHEET+f'{f:04d}',p,j,reference.data.materials[0],collection)
  sd._attr(sheet.data,'skimming',w)
  sd._attr(sheet.data,'entrained',a)
  s.timed(sheet,f-1,p,u)
  loc=cloud[:,:3];vel=cloud[:,3:6]
  axis=vel.copy();bubble=cloud[:,7]<-.5
  axis[bubble]*=.174;axis[bubble,2]+=1.
  drops=s.new_mesh(DROPS+f'{f:04d}',loc,[],bpy.data.materials[HOLD+' • refraction'],collection)
  me=drops.data
  sd._attr(me,'bead',cloud[:,6])
  sd._attr(me,sd.AGE,cloud[:,7])
  sd._attr(me,sd.PARCEL,cloud[:,8].astype('i'),'INT')
  sd._attr(me,sd.VELOCITY,axis,'FLOAT_VECTOR')
  s.timed(drops,f-1,loc,vel)
  s.mod(drops,group)
  if f%34==0:print('Next breath',f,len(p),len(cloud),flush=True)
 pool['Second reach']='Pressure, spray and bubbles on frames 146–213. Each set of drops is live for one exposure.'
 return len(collection.objects)
def verify(sc,take,detail=True):
 root=D/'banks'/take
 report=json.loads((root/'report.json').read_text())
 pool=sc.objects[trail.WATER]
 assert 'Second reach' in pool
 c=bpy.data.collections[HOLD]
 assert len(c.objects)==136
 g=bpy.data.node_groups[HOLD]
 assert all(l.is_valid for l in g.links)
 for k in NUMBERS:
  name=KEY+str(k)
  image=next(a for a in bpy.data.images if a.name.startswith('Flow • '+name+'  |'))
  assert image.users>=2 and image.packed_file
  assert image.colorspace_settings.name=='Non-Color' and image.filepath.startswith('//Packed/')
  assert image.packed_file.size==(root/f'bow{k}'/'interaction.exr').stat().st_size
  graph=pool.modifiers['Surface • '+name].node_group
  assert all(a.is_valid for a in graph.links)
  assert len([n for n in graph.nodes if n.label.startswith('New coverage with previous ')])==2
 for n in range(146,214):
  count,faces,parcels=report[str(n)]
  sheet,drops=[sc.objects[k+f'{n:04d}'] for k in (SHEET,DROPS)]
  assert len(sheet.data.vertices)==count and len(sheet.data.polygons)==faces
  assert len(drops.data.vertices)==parcels and drops.modifiers[-1].node_group==g
  for ob in (sheet,drops):
   cc=ob.animation_data.action.fcurves
   assert all(int(round(curve.evaluate(n)))==0 for curve in cc)
   assert all(int(round(curve.evaluate(n-.55)))==int(round(curve.evaluate(n+.55)))==1 for curve in cc)
   assert len(ob.data.shape_keys.key_blocks)==2
   assert abs(ob.data.shape_keys.animation_data.action.fcurves[0].evaluate(n))<.0005
  if detail or n in (146,151,159,171,182,194,205,213):
   with np.load(root/f'{n:04d}.npz') as data:
    for o,p,u in [(sheet,data['p'],data['u']),(drops,data['grains'][:,:3],data['grains'][:,3:6])]:
     actual=sd._read(o.data.vertices)
     displaced=sd._read(o.data.shape_keys.key_blocks[1].data)
     assert np.array_equal(actual,p) and np.max(np.abs(displaced-p-u/24.))<.000004
 return [len(c.objects),np.sum(list(report.values()),axis=0).tolist()]
