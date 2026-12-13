"""Single-frame source quaternion and original action library."""
import sys
sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
from common import _keys
from footboard import _sample
import perch as P
sc=load('case',others=False,light=False,props=False)
archive={}
for k in ACT:
 o=mesh(sc,k)
 f=np.arange(145.,214.001,.125)
 p=_sample(o,k,f)
 for key in ('f','sk','q','loc','scale','root','rest','raw'):archive[f'{k}{key}']=getattr(p,key)
 print(k,o.name,len(o.data.vertices),o.parent.name)
 print('coords',p.loc[0],p.scale.min(0),p.scale.max(0),'rotation',p.root[0])
 print('action',p.rig.animation_data.action.name,len(p.channels))
 print('paths',[(i,path) for i,path in enumerate(p.paths) if path not in p.channels])
 for i,path in enumerate(p.paths):
  if path not in p.channels:continue
  cs=p.channels[path]
  for j,c in cs.items():archive[f'{k}raw{i}_{j}']=_keys(c)
  t,v=_keys(cs[0]).T
  a=np.count_nonzero((t>145)&(t<214))
  b=np.min(P._dot(p.q[:-1,i],p.q[1:,i]))
  c=np.min(P._norm(p.q[:,i]))
  print(i,a,'count',len(t),'sign',b.round(5),'norm',c.round(4))
np.savez(out/'action.npz',**archive)
