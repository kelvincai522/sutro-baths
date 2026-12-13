"""Sub-frame collision, plant and articulation audit on Blender-evaluated meshes."""
import sys
sys.dont_write_bytecode=True
from stage import Study,np,out,_norm,_dot,_unit
from digits import hands,body
from collision import kinds,tube
from clearance import check
from intersect import count
from scipy.spatial import cKDTree
from action import euler,sweep
from perch import _transpose

def ranges(f,mask):
 ids=np.flatnonzero(mask)
 if not len(ids):return []
 cuts=np.flatnonzero(np.diff(ids)>1)+1
 return [(f[g[0]],f[g[-1]]) for g in np.split(ids,cuts)]

def neighborhoods(a,tag='friends'):
 bench=[Study(tag,k) for k in (486,487)]
 hands=np.flatnonzero((a.w[:,9]+a.w[:,16])>.01)
 torso=np.flatnonzero((a.w[:,3]+a.w[:,7]+a.w[:,8]+a.w[:,14]+a.w[:,15])>.3)
 for b in bench:
  d=[]
  for f in b.time:
   X=a.obj(f)[0]
   Y=b.obj(f)[0]
   tree=cKDTree(Y)
   d.append([f,*[tree.query(X[ix])[0].min()*1e3 for ix in (hands,torso)]])
  d=np.asarray(d);print('Nearest',b.k,'at',d[d[:,1:].argmin(0),0],'hands and upper body mm',d[:,1:].min(0).round(2),flush=True)

def moving(a):
 f=a.time
 source=Study('base',a.k)
 frames=np.arange(144.,216.)
 i=np.searchsorted(f,frames)
 before=source.wskel
 after=a.wskel[i]
 drift=_norm(before-after)*1e3
 print('Peak movement mm',a.k,drift.max(0).round(2),flush=True)
 if a.k==601:assert np.max(drift[:,[12,19]])<.02
 for j in (9,16):
  s=a.wskel[:,j-2:j+1]
  flex=sweep(s[:,1]-s[:,0],s[:,2]-s[:,1])
  link=np.linalg.norm(s[:,2]-s[:,0],axis=1)
  speed=_norm(np.diff(s,axis=0))*24./np.diff(f)[:,None]
  print('arm',j,'reach',link.max().round(4),'elbow min max',np.round([flex.min(),flex.max()],1),'velocity',speed.max(0).round(2),flush=True)
 for j in (3,5):
  r=a.D[:,j,:3,:3]
  x=euler(r)
  print(a.names[j],'min',x.min(0).round(2),'max',x.max(0).round(2),flush=True)
 edge=(frames<=145.)|(frames>=214.)
 print('Untouched vertex difference',abs(a.posed[i[edge]]-source.posed[edge]).max(),flush=True)
 assert np.array_equal(a.posed[i[edge]],source.posed[edge])
 if a.k==485:neighborhoods(a)
 else:
  grip=(a.time>=182.)&(a.time<=199.5)
  h=hands(body(601),9)
  pads=h.ids[h.weights[:,:,2].sum(1)>.5]
  delta=_norm(a.posed[grip][:,pads]-a.posed[a.index(186.),pads])*1e3
  print('Plant',grip.sum(),'samples',len(pads),'tip vertices','travel mm',np.max(delta).round(5),'worst frame',a.time[grip][delta.max(1).argmax()],flush=True)
  assert delta.max()<.08

def sweep_test(a):
 cat=kinds(a)
 keys=[14,15,16,17,24,25,34,35,36,37,44,45,47,55,56,67]
 pairs=np.zeros((8,8),bool)
 for key in keys:
  m,n=divmod(key,10);pairs[m,n]=pairs[n,m]=1
 active=cat>0
 t=a.t[active]
 cat=cat[active]
 result=np.zeros((len(a.time),100),int)
 rail=[]
 for i,f in enumerate(a.time):
  if f<=145 or (a.k==485 and f>=194.) or f>=214:continue
  v=a.posed[i].astype(float)
  h=count(v,t,cat,pairs)
  x=np.sort(cat[h],axis=1)
  result[i]=np.bincount(x[:,0]*10+x[:,1],minlength=100)
  if a.k==601:
   gap,n,ids=check(a,f)
   rail.append([f,gap,float(tube(v,False).min()*1000.)])
 for key in keys:
  if result[:,key].max():
   print('crossing',key,'max pairs',result[:,key].max(),'ranges',ranges(a.time,result[:,key]>0),flush=True)
 if rail:
  q=np.array(rail);i=q[:,1:].argmin(0)
  print('Tube clearance mm, high and low',q[:,1:].min(0),'at',q[i,0],flush=True)
  assert q[:,1:].min()>.05
  np.savetxt(out/'rail.dat',q)
 span=(a.time>=149.)&(a.time<=211.) if a.k==601 else (a.time>=147.)&(a.time<194.)
 assert not np.any(result[span]),np.max(result[span])
 np.savez(out/('cross'+str(a.k)+'.npz'),time=a.time,data=result)

if __name__=='__main__':
 for k in (601,485):
  a=Study(sys.argv[1] if len(sys.argv)>1 else 'fitted',k)
  print(k,'runs',len(a.time),'frames',a.time[0],a.time[-1],flush=True)
  moving(a)
  sweep_test(a)
