"""Verify the posed bodies in world coordinates at four samples per frame.
Compute vertex contact with zero water height, sloping floor, board and trunk.
"""
import numpy as np,sys
from mathutils.bvhtree import BVHTree
from pathlib import Path
src=Path(__file__).resolve().parent
root=src.parent
def audit(tag,alt='solid',step=1):
 k=int(tag=='launch')
 geom=np.load(src/(tag+'.npz'))
 d=np.load(src/(tag+'_'+alt+'.npz'))
 f=d['f'][::step];p=d['p'][::step];phase=f-133*k
 sk=d['sk'];joints=d['joints'][::step]
 rest=geom['bodyV'];tri=geom['bodyT']
 v=np.load(root/'geometry'/'people'/('bm06.npz' if k else 'bm07.npz'))
 w=v['w'].astype('f')/255.
 assert np.max(abs(v['v']-rest))<.00001
 depth=1.487+1.263*(p[:,:,1]-3.22)/80.68
 e=depth+p[:,:,2]
 print(tag,'least clearance from bed',e.min(),'frame',f[np.argmin(e.min(1))],flush=True)
 h=p[:,:,2]
 for label,field in [('near foot',h[:,w[:,12]>.48].min(1)),('far foot',h[:,w[:,19]>.48].min(1)),('high',h.max(1)),('mouth',h[:,w[:,20]>.4].min(1))]:
  index=np.flatnonzero(np.diff(field<0))
  print(tag,label,'crossings',np.round(f[index]+(f[index+1]-f[index])*field[index]/(field[index]-field[index+1]),3),flush=True)
 def make(ix):
  faces=tri[ix[tri].all(1)]
  ids,idx=np.unique(faces,return_inverse=True)
  return ids, idx.reshape((-1,3)).tolist()
 standard={'NearArm':[8,9],'FarArm':[15,16],'head':[4,5,20,21,22,23,24],'body':[0,1,2,3],'hips':[10,11,17,18],
   'L hand':[9],'R hand':[16],'L leg':[11,12],'R leg':[18,19]}
 blocks={x:make(w[:,v].sum(1)>.49) for x,v in standard.items()}
 pairs=[('NearArm','FarArm'),('head','NearArm'),('head','FarArm'),('body','NearArm'),('body','FarArm'),('hips','NearArm'),('hips','FarArm'),('L leg','R leg')]
 counts={pair:[] for pair in pairs}
 for i,t in enumerate(f):
  trees={};bounds={}
  def bbox(label):
   if label not in bounds:
    a=p[i,blocks[label][0]];bounds[label]=(a.min(0),a.max(0))
   return bounds[label]
  def tree(label):
   if label not in trees:
    ids,fac=blocks[label];trees[label]=BVHTree.FromPolygons(p[i,ids].tolist(),fac,all_triangles=True)
   return trees[label]
  for pair in pairs:
   a,b=pair
   lo1,hi1=bbox(a);lo2,hi2=bbox(b)
   if np.any(lo1>hi2) or np.any(lo2>hi1):continue
   n=len(tree(a).overlap(tree(b)))
   if n:counts[pair].append((float(t),n))
 for key,z in counts.items():
  if z:print('overlap',tag,key,len(z),z[0],z[-1],max(z,key=lambda x:x[1]),flush=True)
 print(tag,'complete',len(f),'poses',sum(len(v) for v in counts.values()),'overlapping samples',flush=True)
if __name__=='__main__':
 for t in ('cove','launch'):audit(t,sys.argv[-1] if sys.argv[-1] in ('prev','solid') else 'solid')
