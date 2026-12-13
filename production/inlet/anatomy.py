import numpy as np,sys
sys.path.insert(0,'.')
from belay import scene_pose,mass
from slowpull import move,inverse,unit,matrix
for k,tag in enumerate(['cove']):
 d=np.load('inlet/'+tag+'.npz')
 f,sk,x,r,q=[d[n] for n in ('f','sk','loc','rootq','local')];t=f-133*k
 p,R=scene_pose(sk,q,r,x)
 c=mass(sk,p,R)[0]
 for a in [16,21,23,26,31,37,41,43.25,47,50,54,58,65,71,82]:
  i=np.argmin(abs(t-a));z=move(matrix(r)[i].T,p[i]-x[i])
  print('%5.2f'%f[i],'c',c[i].round(3),'arm',np.int32((z[[7,8,9]]*1000).ravel()),'leg',np.int32((z[[11,12]]*1000).ravel()))
 print('root',matrix(r)[i].round(3))
