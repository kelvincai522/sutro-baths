import numpy as np,json
from gestures import reload_pose,sample
from frustum import projection
from functools import lru_cache
people={q['seed']:(name,i,q) for name in ('lookout','planks','north','deck','saline','action','longpool','southpool','galleries','dive') for i,q in enumerate(json.load(open('geometry/perf/'+name+'.json'))['people'])}
trace=np.load('geometry/sub8.npy')
@lru_cache(None)
def read(k):
 s,n,m=people[k]
 return reload_pose(s,n)
def crowd(k,frs):
 b=read(k);s=sample(b,(frs-1)/24.)
 for i,f in enumerate(frs):
  x,y,z=projection(s.point(5)[i],trace[f-1])
  if -.09<x<1.09 and -.061<y<1.08 and z>0:
   yield [k,s.key,f,*(np.array([x*3840,y*2160,z*100]).astype(int)),*s.p[i].round(2),*s.point(5)[i].round(2)]
if __name__=='__main__':
 import sys
 frs=np.array([int(f) for f in sys.argv[1:]])
 for k in people:
  try:
   for a in crowd(k,frs):print(*a,flush=True)
  except Exception as e:print(k,str(e),file=sys.stderr)
