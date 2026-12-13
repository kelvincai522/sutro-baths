"""Screen-space changes and local fabric fit on the reloaded library."""
import sys
sys.dont_write_bytecode=True
from stage import Study,np,out,_norm,_unit,proj
from waist import test
from checkgrip import run
from digits import hands,body
from collision import probe

def shot(a,b):
 for j in (9,16,5):
  name=a.names[j]
  trajectory=[]
  for f in b.time:
   if f<=145. or f>=214.:continue
   i=a.index(f);u=b.index(f)
   matrix=a.projection[i]
   if j==5:
    x=proj(a.wskel[i,[23,24]],matrix)[:,:2]
    y=proj(b.wskel[u,[23,24]],matrix)[:,:2]
   else:
    mask=a.w[:,j]>.82
    x=proj(a.posed[i,mask],matrix)[:,:2]
    y=proj(b.posed[u,mask],matrix)[:,:2]
   if np.all(x[:,1]>2160):continue
   trajectory.append([f,_norm(x.mean(0)-y.mean(0)),_norm(x-y).max()])
  traj=np.array(trajectory)
  i=traj[:,2].argmax()
  print(a.k,name,'maximum projected change center/point',traj[:,1:].max(0).round(2),'at',traj[i,0],flush=True)

def fingers(a,j):
 h=hands(body(a.k),j)
 t=h.tri
 e=np.unique(np.sort(np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]])),axis=1),axis=0)
 mask=(h.weights[e].sum((2,3))>.001).any(1)
 i,jj=e[mask].T
 pts=a.posed[:,h.ids]
 edges=_norm(pts[:,i]-pts[:,jj])
 dist=_norm(h.ref[i]-h.ref[jj])*.001
 m=edges/dist
 print(a.k,a.names[j],'edge metric',np.percentile(m,[0,.01,.1,1.,99.,99.9,99.99,100]).round(3),flush=True)

if __name__=='__main__':
 run()
 for k in (485,601):
  a=Study('checked',k);b=Study('base',k)
  shot(a,b)
  for j in (9,16):fingers(a,j)
  if k==601:
   r=test(a)
   assert r[:,-1].max()==0. and r[:,1].min()>3.
