import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
src=np.load('cypress/source.npz');t=src['bodyT'];v=src['bodyV'];m=src['bodyM']
fac=np.sort(np.stack([t.reshape(-1),np.roll(t,-1,axis=-1).reshape(-1)],axis=1),axis=1)
e,n=np.unique(fac,axis=0,return_counts=True)
print('topology',np.unique(n,return_counts=True))
g=coo_matrix((np.ones(len(e)),e.T),shape=(len(v),)*2)
nc,q=connected_components(g,directed=False)
for num in np.argsort(-np.bincount(q))[:14]:
 use=q==num;i=np.where(use)[0];f=t[use[t[:,0]]];p=v[f]
 vol=np.sum(np.cross(p[:,0],p[:,1])*p[:,2])/6
 print('part',int(num),'nv',len(i),'nf',len(f),'open',int(np.sum(use[e[n==1,0]])),'mat',np.unique(m[use[t[:,0]]]),'vol',round(float(1e3*vol),3),'bounds',v[i].min(0).round(3),v[i].max(0).round(3))
