"""Keep only connected components that meet the seabed."""
import numpy as np
from pathlib import Path
import scipy.sparse as spp
from scipy.sparse.csgraph import connected_components
p=Path(__file__).resolve().parent
for name in ['lobos','reef','revetment']:
 a=np.load(p/(name+'_fine.npz'))
 f=a['f'];v=a['v']
 g=spp.coo_matrix((np.ones(f.size,dtype='b'),(f.flatten(),np.roll(f,1,axis=1).ravel())),shape=(len(v),len(v)))
 n,c=connected_components(g,directed=False)
 h=np.full(n,1000.,dtype='f')
 np.minimum.at(h,c,v[:,2]); count=np.bincount(c)
 keep=(h<-2.9)&(count>24)
 print(name,n,'components, keep',keep.sum(),'rubble removed',count[~keep].sum())
 ff=f[keep[c[f[:,0]]]]
 used,mapping=np.unique(ff,return_inverse=True)
 vv=v[used].copy()
 if name=='reef':
  vv[:,0]=(vv[:,0]+85)*.76-113.
  vv[:,1]=(vv[:,1]-122)*.79+137.6
  vv[:,2]=(vv[:,2]+2.73)*.721-2.73+np.maximum(0.,1.-np.abs(vv[:,0]+115)*.061)*.72
 ff=mapping.reshape(-1,3).astype('i')
 np.savez(p/(name+'_ground.npz'),v=vv,f=ff)
 print('  vertices',len(vv),'triangles',len(ff))
