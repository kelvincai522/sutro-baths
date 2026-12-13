from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
d=Path('windows/ground/model')
a=np.load(d/'point_lobos.npz');v=a['v'];x,y,z=v.T
v=v[(x>-56)&(x<-31)&(y>91)&(y<131)]
run=LinearNDInterpolator(v[:,:2],v[:,2])
def flight(p,q,sections):
 p=np.array(p);q=np.array(q);delta=q-p
 across=np.array([-delta[1],delta[0],0.]);across/=np.linalg.norm(across)
 print('span',p,q)
 for t,h in sections:
  u=p+t*delta
  print('seat',u.round(2), 'design foot',h,'surface at',np.round(run((u[:,None]+across[:,None]*np.array([-.53,0.,.53])[None,:])[:2].T),2))
 for t in np.linspace(0.,1.,21):
  u=p+t*delta
  z=run((u[:,None]+across[:,None]*np.array([-.65,0.,.65])[None,:])[:2].T)
  if max(z)>u[2]-.042:print('close',round(float(t),2),z.round(1),round(float(u[2]),1))
flight((-40.84,104.14,6.18),(-47.511,107.381,10.558),[(.35,2.01),(.78,1.223)])
flight((-47.24,109.18,10.558),(-39.644,115.967,15.631),[(.124,6.255),(.462,7.986),(.896,9.76)])
flight((-39.644,116.576,15.631),(-39.511,121.056,16.57),[(.138,11.45),(.784,13.71)])
