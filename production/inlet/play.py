import sys
sys.path.insert(0,'.')
from plunge import *
for k,tag in enumerate(['cove','launch']):
 p=np.load('inlet/'+tag+'.npz')
 z=dict(p)
 f=z['f']
 sk=z['sk']
 notes={}
 x,r,q=motion(tag,*[z[n] for n in ('f','sk','loc','rootq','local')],notes)
 z.update(loc=x,rootq=r,local=q)
 np.savez('inlet/'+tag+'_new.npz',**z)
 V,R=scene_pose(sk,q,r,x)
 toe=np.stack([V[:,j]+move(R[:,j],sk[j,1]-sk[j,0])*1.13 for j in (12,19)],axis=1)
 calc=np.concatenate([V,toe],axis=1)
 speed=np.linalg.norm(np.gradient(calc,axis=0)*192.,axis=2)
 print(tag,'velocity',notes['velocity'].round(3),'peak',round(speed.max(),2),'arg',np.unravel_index(speed.argmax(),speed.shape),'lowest foot z',round(toe[:,:,2].min(),3))
 for j in [7,8,9,10,11,12,14,15,16]:
  c=np.sum(unit(q[1:,j])*unit(q[:-1,j]),axis=1)
  if c.min()<.999:print('rapid',j,round(c.min(),3),f[c.argmin()])
