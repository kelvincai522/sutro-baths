"""Solve the near-body gravity/capillary branch on exactly the published basin vertices."""
from pathlib import Path
import sys,numpy as np,time,cv2
D=Path.cwd()/'salute';sys.path.insert(0,str(D.parent))
import trail as t
start=time.monotonic()
def note(*a):print(round(time.monotonic()-start,3),*a,flush=True)
b=np.load(D/'old.npz')
lane=t.Swimmer(t.LANES[0])
a=lane.start;e=219
lane.end=e;lane.dry=e-1
lane.xy=b['xy'].astype('f')
xy=lane.xy
raw=cv2.imread(str(D.parent/'geometry/waves/sea0.png'),cv2.IMREAD_COLOR)
assert raw.shape==(12144,7040,3)
lane.old=t.wide_water(xy,raw[::-1,:,::-1],a,e,1)
lane.old[:,:,1:]/=255.
lane.old[:,:,0]=(lane.old[:,:,0]+.08704)/255.-.08704
del raw
note('Atlas',lane.old.shape)
meta=b['meta']
ix=np.nonzero(b['index'])[0]
cache=b['cache']
ref=t.solve(xy,lane.old,lane)
note('Old patch',np.max(np.abs(ref),axis=(0,1)))
original=np.zeros_like(ref)
fs=[];indices=[];rows=[]
for f in range(a,e+1):
 i=np.flatnonzero((meta[:,1]<f)&(meta[:,2]>f))
 current=i[meta[i,0]>0]
 z=meta[current,0]+f
 original[f-a,current]=cache[z]
 fs.extend([f]*len(z));indices.extend(z);rows.extend(current)
q=np.abs(original-ref)[:-1]
note('Reproducibility checked against previous table',np.max(q,axis=(0,1)),q.mean(),np.sum(q>.00006))
if np.max(q)>.0005:
 for f in (104,112,145,168,192,195,206,213):
  j=f-a
  i=np.argmax(q[j].max(1))
  note('Peak error',f,i,xy[i],ref[j,i],original[j,i])
 sys.exit(3)
series=np.load(D/'motion.npz')
ts=series['f']
for f,p in zip(ts,series['p']):
 if f!=int(f) or f<=145. or f>=214.:continue
 i=int(f)-1
 s=t.smooth(f,145.,152.)*t.smooth(f,214.,207.)
 src=p.copy()
 src[:,:2]=lane.local(src[:,:2])
 lane.p[i]+=s*(src-lane.p[i])
fresh=t.solve(xy,lane.old,lane)
take=range(146,214)
level=dict(np.load(D/'original252.npz'))
even=np.zeros_like(original)
for f in take:
 j=f-a
 phase=t.smooth(f,145.,151.)*t.smooth(f,214.,203.)
 mask=t.smooth(f,meta[:,1],meta[:,1]+3.)*t.smooth(f,meta[:,2],meta[:,2]-3.)
 delta=(fresh[j]-original[j])*np.float32(phase*mask[:,None])
 even[j]=delta
 active=np.flatnonzero(delta.any(axis=1))
 assert np.all((meta[active,1]<f)&(meta[active,2]>f))
 assert np.all(b['index'][active]>0)
 u,v=level['x'],level['y']
 i=np.searchsorted(u,xy[active,0]);h=np.searchsorted(v,xy[active,1])
 assert np.max(abs(u[i]-xy[active,0]))<.000005
 assert np.max(abs(v[h]-xy[active,1]))<.000005
 w=int(f-level['f'][0])
 level['z'][w,h,i]+=delta[active,0]
 level['foam'][w,h,i]=np.clip(level['foam'][w,h,i]+delta[active,1],0.,1.)
f=np.asarray(fs);id=np.array(indices);k=np.array(rows)
values=cache[id]+even[f-a,k]
diff=(values!=cache[id]).any(1)
sel=id[diff].astype('i')
assert np.min(f[diff])>=146 and np.max(f[diff])<=213 and np.unique(sel).size==len(sel)
note('Revised',len(sel),int(np.min(f[diff])),int(np.max(f[diff])),'max deltas',np.max(abs(even),axis=(0,1)))
np.savez(D/'layer.npz',index=sel,values=values[diff],reference=cache[sel])
np.savez(D/'level252.npz',**level)
