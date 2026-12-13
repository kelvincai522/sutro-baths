"""Explicit bedding, block joints and flaked edges for the sandstone and grey shale.
The bulk geometry follows the surveyed point cloud. Lensing and erosion at
submetre scales are an interpretation, not an archaeological measurement.
"""
from bench import *
from scipy.ndimage import map_coordinates
import sys

def texture(at,width,seed):
 rng=np.random.default_rng(seed)
 noise=rng.standard_normal((48,48,48))
 return map_coordinates(noise,(at/width).T,mode='grid-wrap',order=1,prefilter=False)
def plane(t,seed,warp=0.):
 rng=np.random.default_rng(seed)
 limits=np.cumsum(np.r_[0,rng.uniform(.42,1.87,350)])-134.
 at=np.searchsorted(limits,t)-1
 frac=(t-limits[at])/(limits[at+1]-limits[at])
 return np.minimum(frac,1.-frac),frac,at

def form(label,erosion,gain):
 a=dict(np.load(d/'bench.npz'))
 x0=a['x'];normal=a['k'];q=a['q']
 x,y,z=x0.T
 mo=area(x0)
 clear=ease(normal[:,2],.968,.52)
 # Original compass direction of the outward face. Do not dislodge the roots in the turf.
 active=mo*(.17+.83*clear)
 big=texture(x0,4.7,545)
 weather=texture(x0,.668,121)
 gritty=texture(x0,.196,452)
 abrade=texture(x0,.4,7307)
 slip=texture(x0,[1.4,2.43,.93],812)
 slope=texture(x0,[2.9,.78,3.15],492)
 warp=.362*big+.117*slip+.044*abrade+.018*gritty
 # Three fracture directions. Lenses pinch out under the resistant sandstone.
 zeta=z-21.+.408*x+.213*(y-122.)+.451*np.sin(x*.413-.126*y)+warp+.278*slope
 shear=x*.806-.369*z+.259*y-.491*big+.287*slip+.14*weather
 b0,r0,j0=plane(zeta/.851,597)
 b1,r1,j1=plane(shear/2.73,390)
 b2,r2,j2=plane((.301*y-.411*x+.166*z+warp*.515)/2.047,59)
 lamina,part,_=plane(zeta/.231+.13*abrade,525)
 line=ease(b0,.139,.008)
 flake=ease(lamina,.249,.018)
 joint=ease(b1,.081,.004)
 short=ease(b2,.066,.0)*ease(slope+.173*abrade,-.394,.248)
 crown=np.random.default_rng(610).uniform(-1,1,(350,350))[j0,j1]
 recess=np.random.default_rng(101).uniform(-1.,1.,350)[j0]
 quartz=ease(recess,-.461,.441)
 # Alternate hard bed and recess. A step is only as pronounced as the exposed face.
 deep=.136*quartz+.079*recess+.132*crown+.143*big-.124*slip+.084*weather+.045*gritty
 overhang=.158*ease(r0,.07,.926)+.059*ease(r1,.94,.07)
 spall=erosion*(line*.153+joint*.205+short*.145+.078*(1.-quartz)*flake)
 chipped=deep+overhang-spall
 # Separate shallow angular grooves from the broader rock relief.
 contour=np.clip(chipped,-.538,.71)*gain
 tangent=unit(normal*.45+np.array([-.061,-.49,.16]))
 offset=active[:,None]*tangent*contour[:,None]
 old=np.cross(x0[q[:,1]]-x0[q[:,0]],x0[q[:,2]]-x0[q[:,0]])
 from scipy.sparse import csr_matrix
 adj=csr_matrix((np.ones(q.size,'i'),(q.ravel(),np.repeat(np.arange(len(q)),3))),shape=(len(x0),len(q)))
 def failures(sub):
  f=q[sub]
  a=x0[f[:,0]]+offset[f[:,0]]
  c=x0[f[:,2]]+offset[f[:,2]]
  b=x0[f[:,1]]+offset[f[:,1]]
  nn=np.cross(b-a,c-a)
  return sub[np.einsum('ij,ij->i',nn,old[sub])<.073*np.einsum('ij,ij->i',old[sub],old[sub])]
 bad=failures(np.arange(len(q)))
 for j in range(606):
  if j%50==0:print(j,len(bad),flush=True)
  if len(bad)==0:break
  faces=q[bad];p=faces.ravel();values=offset[faces].mean(axis=1)
  offset[p]=.712*np.repeat(values,3,axis=0)+.288*offset[p]
  offset[p[mo[p]<=0]]=0.
  bad=failures(np.unique(adj[p].indices))
 assert not len(failures(np.arange(len(q))))
 assert len(bad)==0
 sx=x0+offset
 # Iron-stained beds catch more light. The fine, fissile portion is darker.
 attr=a['b'].copy()
 unweathered=.774+.165*recess+.061*gritty+.086*slip+.114*crown+.038*weather
 ao=np.clip(1.-.211*line-.183*joint-.185*short-.118*(1.-quartz)*flake,.44,1.)
 attr[:,2]*=1.+active*(np.clip(unweathered*ao,.322,1.335)-1.)
 attr[:,1]*=1.-.984*active
 print('Eroded upper face',label,'adjusted',np.sum(mo>0),'vertices',len(x0),'maximum erosion',np.max(np.linalg.norm(offset,axis=-1)),'m')
 # Preserve survey vertices outside the selected patch and extend indices only on the seaward face.
 np.savez(d/('beds'+label+'.npz'),p=sx.astype('f'),q=q,v=a['v'],idx=a['source'],material=attr.astype('f'),original=x0[:len(a['v'])].astype('f'))
if __name__=='__main__':form(sys.argv[1],*map(float,sys.argv[2:]))
