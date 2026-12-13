"""Measure the actual displaced wetted surface of each long-pool swimmer."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path.cwd()/'fir'),str(Path.cwd()/'whitecap')]
from env import *
from ebb import ACTORS
labels=ACTORS.values()
from mathutils import Matrix
source=ROOT/'scene'/'TOWER.blend'
base=ROOT/'oars'
settings={288:(-12,99),293:(-12,99),294:(-12,99),252:(205,309),225:(215,399),242:(292,393),223:(226,360),241:(219,396)}
def record(k,disp):
 name=next(x for x in labels if x.endswith(str(k)))
 lo,hi=settings[k]
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 with bpy.data.libraries.load(str(source),link=False) as (a,b):
  b.objects=[name]
 o=b.objects[0];r=o.parent
 for ob in [r,o]:sc.collection.objects.link(ob)
 f=np.arange(lo,hi+.01,disp)
 skinned=capture(o,f)
 keys=[setframe(sc,lo)]
 log(k,name,r.scale[:],skinned['scale'].min(),skinned['scale'].max(),skinned['offset'].max())
 e=o.evaluated_get(keys[0])
 idx,mat=triangles(e.data)
 log(k,'count',len(e.data.vertices),len(idx),[s.material.name if s.material else '-' for s in o.material_slots],np.bincount(mat))
 q=len(e.data.vertices)
 out=np.empty((len(f),q,3),'f')
 arm=np.empty((len(f),25,3,4),'f')
 for i,t in enumerate(f):
  g=setframe(sc,t)
  e=o.evaluated_get(g);rr=r.evaluated_get(g)
  out[i]=pts(e)
  for n,bn in enumerate(P.BONES):
   pose=rr.pose.bones[bn]
   coord=rr.matrix_world@pose.matrix
   arm[i,n,:,:3]=np.array((coord.to_3x3()@pose.bone.matrix_local.to_3x3().inverted()).normalized())
   arm[i,n,:,3]=np.asarray(coord.translation)
  if i%120==0:log(k,t,out[i].min(0),out[i].max(0))
 np.savez(base/f'measure{k}.npz',p=out,idx=idx,mat=mat,arm=arm,**skinned)
 log('Done',k,out.shape)
for v in sys.argv[sys.argv.index('--')+1:]:record(int(v),.25 if v=='252' else .5)
