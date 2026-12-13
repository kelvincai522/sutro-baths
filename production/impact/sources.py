from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
folder=Path('geometry/spray/detail_dive')
sm=np.load(folder/'spray.npy')
def stats(f):
 sf=np.load(folder/('skin%04d.npz'%(f-1)))
 p,u,tri,m=map(sf.get,('p','vel','tri','foam'))
 if len(tri)==0:return
 adj=csr_matrix((np.ones(tri.size,'i'),(tri.ravel(),np.roll(tri,-1,axis=1).ravel())),(len(p),)*2)
 nr,lab=connected_components(adj,directed=False);size=np.bincount(lab)
 iz=(p[:,2]>.097)
 if not iz.any():return
 idx=np.unique(lab[iz])
 pick=(np.abs(sm[:,7]*24+1-f)<.4999)
 emit=sm[pick]
 if len(emit)==0:return
 top=p[:,2].max();mark=p[:,2]>.36*top
 q=p[mark];v=u[mark]
 print('%d %2.2f m n %d high %d units %d >40 %d >350 %d'%(f,top,len(p),iz.sum(),len(idx),sum(size[idx]>40),sum(size[idx]>350)),
  'cent',q.mean(0).round(2),'v',v.mean(0).round(2),'sd',v.std(0).round(2),'spray',np.mean(emit[:,3:6],axis=0).round(2))
for f in range(417,445):stats(f)
