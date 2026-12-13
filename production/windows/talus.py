"""Keep the low detrital banks distinct from exposed cliff and the shore platform."""
from projected import *
def load(name):return dict(np.load(P/(name+'.npz')))
def save(name,d):
 assert len(d['index'])==len(d['v'])==len(d['r'])==len(d['scale'])
 np.savez(P/(name+'.npz'),**d)
def settle(src,dest):
 d=load(src)
 x,y,z=d['v'].T
 # The largest rock fragments collect on the talus below the outcrops.
 # The exposed rock on the skyline is the underlying bed.
 peak=ease(z,12.71,23.9)*ease(y,91.,102.)
 steep=1.-normals(d['v'][:,:2])[:,2]
 soft=peak*(1.-.347*steep)
 coastal=ease(z,3.,8.17)*ease(y,97.,109.)*(1.-soft)
 d['scale']*=(1.-.741*soft-.209*coastal)[:,None]
 d['v'][:,2]-=.239*soft+.053*coastal
 if src=='grains':
  print('Highest fragment',d['v'][887])
  d['v'][887,2]-=1.18
 save(dest,d)
def background():
 d=load('breaks')
 for j,v,s in [(3,(.31,.05,-.54),(1.,.97,.902)),(4,(-.276,1.242,-1.487),(.943,1.131,.837)),(5,(.772,1.741,.066),(.937,1.,.903)),(7,(.268,.74,-1.624),(.94,1.04,.85)),(9,(-.26,1.,.53),(.946,1.09,1.053))]:
  d['v'][j]+=v;d['scale'][j]*=s
 # Approximate the furrows at the crown by overlapping the ends of two
 # strata. No rock is displaced towards the intake walkway.
 save('laid',d)
def scrub():
 d=load('low')
 x,y,z=d['v'].T
 high=ease(z,13.,22.)*ease(y,95.,108.)
 d['scale']*=(1.+.373*high)[:,None]
 save('pruned',d)
if __name__=='__main__':
 settle('grains','recessed');settle('flakes','worn');scrub();background()
