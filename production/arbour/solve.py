from pathlib import Path
import numpy as np,sys
sys.path.insert(0,str(Path.cwd()))
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from countenance import MODELS,P,mask
def components(x,faces):
 f=faces
 g=csr_matrix((np.ones(len(f)*3),(f.ravel(),f[:,[1,2,0]].ravel())),shape=(len(x),)*2)
 n,b=connected_components(g,directed=False)
 return [np.flatnonzero(b==i) for i in range(n)]
def read(k):
 a=dict(np.load('arbour/tracing'+str(k)+'.npz'))
 for tag in list(a):
  if a[tag].dtype==np.float32:a[tag]=a[tag].astype(float)*1000.
 return a
def select(a,tag,index):
 return np.unique(a[tag+'_f'][a[tag+'_mi']==index])
if __name__=='__main__':
 import collections
 for k in (137,138,141):
  a=read(k);skin=a['b976'];j=a['j976'];h=a['h976']
  print(k,a['b_mats'][6],a['h_mats'][-5:])
  idx=select(a,'j',list(a['j_mats']).index('Balcony • Collar studs'))
  idx=idx[j[idx,0]>0]
  for t in ('865','976','1005'):
   q=a['j'+t];v=a['b'+t]
   print(t,v[9008].round(2),(v[9008]-q[idx].mean(0)).round(2))
  for tag in ('b','h'):
   co=components(a[tag+'976'],a[tag+'_f'])
   for it,nm in enumerate(a[tag+'_mats']):
    if 'hair' not in nm and 'Groom' not in nm:continue
    ids=select(a,tag,it)
    typ=set(ids)
    assemblies=[v for v in co if v[0] in typ]
    print(k,nm,len(ids),len(assemblies),collections.Counter(len(v) for v in assemblies).most_common(5))
