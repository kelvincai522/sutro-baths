"""Check the baked point identity, shutter positions and topology across a saved Blender file."""
from pathlib import Path
import numpy as np,bpy,json,sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
import aeration as A
args=sys.argv[sys.argv.index('--')+1:]
case=args[0] if args else 'survey'
fname=base/case/'check.blend'
with bpy.data.libraries.load(str(base.parent/'scene'/'TOWER.blend'),link=False) as (src,tgt):
 tgt.objects=[A.AER]
ob=bpy.data.objects[A.AER];sc=bpy.context.scene;sc.collection.objects.link(ob)
originals=len(sc.objects),len(bpy.data.meshes),len(bpy.data.images)
print('Install',A.apply(sc,case),flush=True)
assert originals==(len(sc.objects),len(bpy.data.meshes),len(bpy.data.images)-2)
print('Repeat',A.apply(sc,case),flush=True)
sc.frame_set(455)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(fname),relative_remap=False,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(fname),load_ui=False,use_scripts=False)
sc=bpy.context.scene
ob=sc.objects[A.AER]
print('Portable',A.verify(sc,case),flush=True)
def read(data,k='co',dim=3,dtype='f'):
 v=np.empty(len(data)*dim,dtype=dtype)
 data.foreach_get(k,v);return v.reshape(len(data),dim)
def at(f):
 sc.frame_set(int(f),subframe=f-int(f))
 bpy.context.view_layer.update()
 graph=bpy.context.evaluated_depsgraph_get()
 result=ob.evaluated_get(graph).data
 return result
def positions(f,data):
 m=at(f);p=read(m.vertices)
 if len(p)==0:return 0,0.
 assert len(p)%42==0,len(p)
 idx=read(m.attributes[A.INDEX].data,'value',1,'i').ravel()
 assert (idx[::42,None]==idx.reshape(-1,42)).all()
 x=p.reshape(-1,42,3)
 center=x.mean(axis=1,dtype='d')
 d=data[idx[::42]]
 expected=d[:,:3]+d[:,4:7]*(f-round(f))
 diff=np.abs(center-expected).max()
 assert diff<.000026,(f,diff,idx[:3],center[:2],expected[:2])
 return len(center),diff
def tests():
 peak=0.
 for i in [433,435,439,444,448,453,456,461,464,469,474,478,484,495,501,503,504]:
  d=np.load(base/case/f'{i:04}.npy')
  cast=[positions(i+s,d) for s in [-.164,0.,.164]]
  assert len(set(x[0] for x in cast))==1
  peak=max(peak,max(x[1] for x in cast))
  print('Glints',i,cast[1][0],flush=True)
 print('Worst velocity error',peak)
tests()
t=ob.modifiers[-1].node_group
out=next(x for x in t.nodes if x.type=='GROUP_OUTPUT')
# Branch just before the partition between fine and large bubbles.
pock=next(x for x in t.nodes if x.bl_idname=='GeometryNodeMeshToPoints')
wire=t.nodes.new('GeometryNodePointsToVertices')
t.links.new(pock.outputs[0],wire.inputs[0])
r=t.nodes.new('GeometryNodeInputRadius')
flag=t.nodes.new('GeometryNodeStoreNamedAttribute');flag.data_type='FLOAT';flag.domain='POINT';flag.inputs['Name'].default_value='Measured'
t.links.new(pock.outputs[0],flag.inputs['Geometry'])
t.links.new(r.outputs[0],flag.inputs['Value'])
t.links.new(flag.outputs[0],wire.inputs[0])
t.links.new(wire.outputs[0],out.inputs[0])
total=0;worst=rad=0
for i in range(433,505):
 d=np.load(base/case/f'{i:04}.npy')
 for s in [-.164,0.,.164]:
  m=at(i+s)
  assert len(m.vertices)==len(d),(i,s,len(m.vertices),len(d))
  idx=read(m.attributes[A.INDEX].data,'value',1,'i').ravel()
  assert np.array_equal(np.sort(idx),np.arange(len(d)))
  pts=read(m.vertices)
  diff=np.abs(pts-(d[idx,:3]+s*d[idx,4:7])).max()
  rerr=np.abs(read(m.attributes['Measured'].data,'value',1).ravel()-d[idx,3]).max()
  assert diff<.000025 and rerr<.0000001,(i,s,diff,rerr)
  worst=max(worst,diff);rad=max(rad,rerr)
  total+=len(d)
print('Checked',total,'subframe particle locations across 72 exposures. Max metre error',worst,'radius',rad,flush=True)
