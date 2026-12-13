import fast_simplification as fs, numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
from frustum import projection
root=Path(__file__).resolve().parent
p=np.load('geometry/sub8.npy')
for name,factor in [('lobos',.773),('reef',.834),('revetment',.723)]:
 raw=np.load(root/(name+'.npz'))
 v=raw['v'];f=raw['f']
 vv,ff=fs.simplify(v.astype('d'),f.astype('i'),target_reduction=factor,agg=6.1)
 print(name,len(vv),len(ff),np.round(vv.min(0),3),np.round(vv.max(0),3))
 assert np.all(np.isfinite(vv))
 t=cKDTree(vv)
 print('  original vertex distance to reduced points',np.percentile(t.query(v)[0],[50,90,99,99.99]).round(3))
 np.savez(root/(name+'_fine.npz'),v=vv.astype('f'),f=np.asarray(ff,dtype='i'))
 for k in [1090,1134,1220,1294,1327,1440]:
  eye=p[k-1]; pts=vv
  proj=projection(pts,eye);u,y,z=proj.T
  q=(pts-eye[:3])*(-eye[0]/(pts[:,0]-eye[0]))[:,None]+eye[:3]
  eligible=(q[:,1]>0)&(q[:,1]<84)&(q[:,2]>1.42)&(q[:,2]<12.47)&(u>0)&(z>0)&(y>0)&(y<1)&(pts[:,2]>-2.7)
  if eligible.sum()>0:print('  ',k,np.round([u[eligible].min(),u[eligible].max(),y[eligible].min(),y[eligible].max()],3))
