from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
a=dict(np.load('riprap/faces.npz'))
V=[a['v'+str(j)].astype(float) for j in range(56)]
S=a['scale'].astype(float)
R=a['rot'].astype(float)
I=a['i'].copy();P=a['pos'].astype(float)
def shape(j):return V[I[j]]*S[j]@R[j].T+P[j]
def labels(j):return str(a['name'+str(j)]).split(' • ')[-1][:-2]
def family(j):return labels(I[j])
def camera(coord,f=121):
 m=a['P'+str(f)]
 p=coord@m[:3,:3].T+m[:3,3]
 w=coord@m[3,:3]+m[3,3]
 return np.column_stack((p[:,:2]/w[:,None]*[1920.,-1080.]+[1920.,1080.],w))
if __name__=='__main__':
 v=shape(9681);print('Target',v.min(0),v.max(0))
 for j in (9681,9684,1039):print(j,family(j),camera(P[[j]])[0])
 distance=np.linalg.norm(P-P[9681],axis=1)
 print('Nearest',[(int(j),int(I[j]),round(float(distance[j]),2)) for j in np.argsort(distance)[:16]])
