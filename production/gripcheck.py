from motion import *
from railcheck import palm
from scipy.spatial.transform import Rotation
def rq(Q):
 Q=np.array(Q)
 return Rotation.from_quat(Q[..., [1,2,3,0]].reshape(-1,4)).as_matrix().reshape(Q.shape[:-1]+(3,3))
def forearm(group,i,key):
 a=np.load('geometry/perf/'+group+'.npz')
 fr=a[str(i)+'_fr']
 b=Body(key,(fr-1)/24.)
 b.world=rq(a[str(i)+'_root'])
 b.p=a[str(i)+'_loc']
 q=rq(a[str(i)+'_local'])
 b.Q[:,0]=q[:,0]
 for k,par in enumerate(b.parents[1:]):
  b.Q[:,k+1]=b.Q[:,par]@q[:,k+1]
 return b
if __name__=='__main__':
 for group in ['north','lookout','sun','planks','galleries']:
  meta=json.load(open('geometry/perf/'+group+'.json'))
  for i,m in enumerate(meta['people']):
   if 'rail' not in m['name']:continue
   b=forearm(group,i,m['key'])
   delta=b.point(9)[:,[1,2]]
   if group in ('north','lookout'):
    h=P+(.985 if group=='north' else .85)
    delta-=np.array([79.632 if group=='north' else 81.29,h])
   elif group=='sun':delta-=np.array([22.127,D+.862])
   elif group=='planks':
    y0=DIVIDERS[abs(DIVIDERS-b.p[0,1]).argmin()]
    delta-=np.array([y0-.188,D+.862])
   elif group=='galleries':continue
   print(group,i,m['key'],'wrist mm from rail center  y,z',np.round(delta.min(0)*1000),np.round(delta.max(0)*1000))
