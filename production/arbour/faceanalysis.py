from pathlib import Path
import numpy as np,sys
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0,str(Path.cwd()))
from countenance import mask,MODELS
q=np.load(MODELS/'sm09.npz')
a=np.load('arbour/inspect.npz')
f=a['f'];pts=a['t950']*1000.
sp=csr_matrix((np.ones(len(f)*3),(f.ravel(),f[:,[1,2,0]].ravel())),shape=(len(pts),)*2)
n,b=connected_components(sp,directed=False)
if __name__=='__main__':
 print(n)
 for i in range(n):
  k=np.flatnonzero(b==i)
  if i<8 or k[0]<2798<k[-1] or i%6==4:
   print(i,k[0],len(k),np.round(pts[k].min(0)),np.round(pts[k].max(0)),a['mi'][b[f[:,0]]==i][0])
p=q['f'][q['mi']==list(q['materials']).index('skin')]
def probe(Q,F,X,Z):
 points=Q[F]
 valid=(points[:,:,1].max(1)<-80.)&(points[:,:,2].max(1)>Z.min()-1)&(points[:,:,2].min(1)<Z.max()+1)
 triangles=points[valid]
 base=triangles[:,0]
 v1=triangles[:,1]-base; v2=triangles[:,2]-base
 x=(X[...,None]-base[:,0]);z=(Z[...,None]-base[:,2])
 denom=v1[:,0]*v2[:,2]-v2[:,0]*v1[:,2]
 u=np.divide(x*v2[:,2]-z*v2[:,0],denom,where=denom!=0,out=np.full_like(x,-1.))
 v=np.divide(z*v1[:,0]-x*v1[:,2],denom,where=denom!=0,out=np.full_like(x,-1.))
 y=base[:,1]+u*v1[:,1]+v*v2[:,1]
 ok=(u>=-.00001)&(v>=-.00001)&(u+v<=1.00001)
 return np.where(ok,y,999).min(-1)
if __name__=='__main__':
 x,z=np.meshgrid(np.arange(0,51,5.),np.arange(628.,677.,3.))
 for fr in [950]:
  y=probe(a[str(fr)]*1000.,p,x,z)
  print('x',x[0])
  for ix in range(len(x)):print(int(z[ix,0]),np.round(y[ix]).astype(int))
