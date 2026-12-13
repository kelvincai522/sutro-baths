import numpy as np,sys
sys.path.insert(0,'.')
from belay import scene_pose,mass
from spec import BOARDS
for k,tag in enumerate(['cove','launch']):
 source=np.load('inlet/'+tag+('.npz' if len(sys.argv)<2 else '_new.npz'))
 f,sk,x,r,q=[source[n] for n in ('f','sk','loc','rootq','local')]
 p,R=scene_pose(sk,q,r,x)
 c=mass(sk,p,R)[0]
 j=0 if k else 1
 b=BOARDS[j if k else 5]
 t=f-133*k
 print(tag,'sk',len(source['bodyV']),sk[5,0],q.shape)
 toe=np.stack([p[:,n]+(R[:,n]@(sk[n,1]-sk[n,0])*1.13) for n in (12,19)],axis=1)
 for a in [16,21,23,26,31,37,41,43,44,45,47,49,51,53,55,57,61,65,72,79]:
  i=np.argmin(abs(t-a))
  if not k:print('%3d p %.2f z %.3f com %.2f v%.2f head%.2f ankle%.2f tips%.2f %.2f hands%.2f %.2f'%(f[i],x[i,j],x[i,2],c[i,2],(c[i+4,2]-c[i-4,2])*24,p[i,5,2],p[i,12,2],*toe[i,:,2],p[i,9,2],p[i,16,2]))
 if k:
  for a in [150,156,165,172,174,176,178,181,185,190,195,200]:
   i=np.argmin(abs(f-a));print(a,np.r_[x[i,j],x[i,2],c[i,2],p[i,5,2],toe[i,:,2]].round(3))
