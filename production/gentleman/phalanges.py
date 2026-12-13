"""Get finger chains in mm, original individual weights, and current palette deflections."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
out=Path(__file__).resolve().parent
sys.path[:0]=[str(out),str(out.parent)]
import numpy as np
import tailoring as T
from perch import _x,_y,_z,_unit,_dot,_norm
from scipy.spatial.transform import Rotation as R
from types import SimpleNamespace as NS

def hand():
 # Recreate the unposed hand of this specific model, fit to each phalanx prior to skinning.
 data=np.load('geometry/people/sm09.npz')
 import json
 meta=json.loads(data['meta'].item())
 rng=T.random.Random(4537+298*9)
 age=rng.uniform(.0,.23)
 height=rng.uniform(1.676,1.885)
 muscle=rng.uniform(.098,.67)
 mass=rng.uniform(-.214,.532)
 assert age==meta['age'] and height==meta['height'] and mass==meta['mass']
 v=T.faceshape(T.morph('male',[.59,.161,.249],age,muscle,mass),9,age)
 mag=height/np.ptp(v[:13380,1]);bottom=v[:13380,1].min()
 v=T.zup(v*mag)
 v[:,2]-=bottom*mag
 v-=meta['hip']
 p,f,w,u,idx=T.part('body',v)
 c=T.ref[idx];x=np.abs(c[:,0]);z=c[:,2]
 keep=(z>1.421)|(T.weight_sum(w,['Hand'])>.047)|(x>.448)|(z<.115)
 mapping=idx[np.unique(f[keep[f].any(axis=1)])]
 offset=np.full(len(v),-1,int);offset[mapping]=np.arange(len(mapping))
 q=T.bone_ends(v)
 ends=np.array([[q['finger%d-%d.L'%(j,n)] for n in range(1,4)] for j in range(1,6)])
 joint=np.concatenate([ends[:,:,0],ends[:,2:,1]],axis=1)
 assert np.max(abs(joint[:,1:]-ends[:,:,1]))<1.e-6
 center=data['sk'][9,0]
 axis=_unit(joint[1,0]-joint[4,0])
 along=_unit(joint[2,3]-joint[2,0])
 around=_unit(np.cross(axis,along))
 sign=-np.sign(around[0])
 U=np.column_stack((along,_unit(np.cross(along,around)),-around))
 weights=np.zeros((len(v),5,3))
 for i in range(5):
  for d in range(3):
   a,b=np.array(T.wfile['finger%d-%d.L'%(i+1,d+1)]).T
   weights[a.astype(int),i,d]=b
 weights=weights[mapping]
 active=np.unique(data['f'][data['mi']==1])
 ids=active[data['w'][active,9]>20]
 back=np.full(len(data['v']),-1)
 back[ids]=np.arange(len(ids))
 tri=back[data['f']];tri=tri[tri.min(axis=1)>=0]
 assert np.all(abs(T.fingers(v,False,9)[mapping[ids]]-data['v'][ids])<1.e-6)
 mm=lambda a:((a-center)@U)*1000.
 pre=np.load('geometry/close/liveliness142.npz')
 return NS(ref=mm(v[mapping[ids]]),ids=ids,tri=tri,weights=weights[ids],axis=axis,along=along,around=around,
           sign=sign,U=U,center=center,joint=mm(joint),base=mm(data['v'][ids]),now=mm(data['v'][ids]+pre['bodybase'][ids]),
           move=1000*pre['body'][ids]@U,delta=1000*pre['bodybase'][ids]@U)
def rep(h):
 print('index direction',h.axis,'along',h.along,'around',h.around,'sign',h.sign,'axes',h.U)
 print('joint coordinates',h.joint.round(1))
 print('weights',h.weights.shape,np.percentile(h.weights.sum((1,2)),[0,10,50,90,100]))
 print('hand ids',h.ids.min(),h.ids.max(),len(h.ids))
 for a in [h.ref,h.base,h.now,h.move,h.delta]:
  print(a.min(0).round(3),a.max(0).round(3))
 for name,a in zip(['straight','rest','present','active'],[h.ref,h.base,h.now,h.now+h.move]):
  print('pose',name)
  for j in range(5):
   p=a[h.weights[:,j,2]>.88]
   center=np.mean(p,axis=0)
   print(j,len(p),center.round(2),p.min(0).round(2),p.max(0).round(2),'spread',np.linalg.svd(p-center,compute_uv=False).round(2))
  e=np.unique(np.sort(np.vstack((h.tri[:,[0,1]],h.tri[:,[1,2]],h.tri[:,[2,0]])),axis=1),axis=0)
  d=_norm(a[e[:,0]]-a[e[:,1]])/_norm(h.ref[e[:,0]]-h.ref[e[:,1]])
  print('Ratios',np.percentile(d,[0,.5,1,5,50,95,99,99.5,100]).round(2))
if __name__=='__main__':rep(hand())
