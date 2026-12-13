"""A drop leaves the extremities with the velocity of the skin at detachment.
Integrate air drag and gravity. Record a frame sample before and after the visible arc."""
from rehearsal import read,sample,people
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from spec import BOUNCE
home=Path('geometry/close')
def smooth(x):
 d=x.clip(0,1);return d*d*(3.-2.*d)
def unit(v):return v/np.maximum(1e-18,np.linalg.norm(v,axis=-1,keepdims=True))
def spray(k=444):
 b=read(k)
 board=4 if k==444 else 1
 origin=BOUNCE[board]*24.+1.
 print(k,b.key,origin)
 q=np.load('geometry/people/'+b.key+'.npz');rng=np.random.default_rng(k*5115);u=rng.uniform
 jumps=[(9,36,-3.1,1.711),(16,43,-2.734,1.612),(9,13,4.35,1.79),(16,11,4.74,1.38),(12,47,.53,.863),(19,52,1.163,.895),(10,14,-.12,1.63),(17,12,.33,1.383),(8,9,-2.,1.57),(15,13,-1.942,1.667)]
 t=[];loc=[];vel=[];rd=[];fate=[];joints=[]
 for j,n,dt,s in jumps:
  f=origin+dt+rng.normal(0,s,n)
  f=np.clip(f,origin-7.32,origin+8.73)
  body=sample(b,((f[:,None]+np.array([-.133,0,.133]))-1.).ravel()/24.)
  w=q['w'][:,j]
  ids=np.flatnonzero(w>210)
  offs=q['v'][ids]-body.sk[j,0]
  norm=np.linalg.norm(offs,axis=1)
  mass=(norm/norm.max())**(7.1 if j in (9,16) else 3.)
  if j in [10,17]:
   mats=np.unique(q['f'][q['mi']==list(q['materials']).index('cloth')])
   mass*=np.isin(ids,mats);mass+=.00000001
  vertex=offs[rng.choice(len(ids),n,p=mass/mass.sum())]
  bodypos=body.point(j)
  away=((body.world@body.Q[:,j])@np.repeat(vertex,3,axis=0)[...,None]).squeeze(-1)
  points=(bodypos+away).reshape(-1,3,3)
  v=(points[:,2]-points[:,0])*(24./.266)
  p0=points[:,1]
  r=.00067+.00278*rng.beta(1.68,2.76,n)
  v+=unit(away[1::3])*u(.067,.413,(n,1))
  v+=rng.normal(0.,.177,(n,3))
  # A few smaller drops follow the rotating extremities later and are slowed more quickly.
  v*=u(.92,1.037,(n,1))
  if j in [12,19]:
   y=(78.07 if k==444 else 42.716)
   if k==444:
    v[:,1]-=u(.36,.83,n)
   else:v[:,0]-=u(.33,.96,n)
  loc.append(p0);vel.append(v);t.extend(f);rd.extend(r);fate.extend(u(13.,28.,n));joints.extend([j]*n)
 origin_p=np.concatenate(loc);start=np.asarray(t);radius=np.asarray(rd);life=np.asarray(fate);v=np.concatenate(vel);count=len(v)
 p=origin_p.copy();f0=int(start.min()-2.);f1=int(start.max()+31.)
 step=1./24./12.
 drag=.48*3.*1.216/(8.*998.*radius)
 # For an ellipsoidal drop of equal volume, drag slightly increases when the long axis is oblique.
 ca=drag[:,None]*(.872+u(.0,.31,(count,1)))
 flow=np.array([.13,.041,0.]);g=np.array([0.,0.,-9.80665])
 times=[];sample_xyz=[];velocities=[]
 for nr in range((f1-f0)*12+1):
  now=f0+nr/12.
  if nr%12==0:
   times.append(now);sample_xyz.append(p.copy());velocities.append(v.copy())
  dt=np.clip((now+1/12.-start)/24,0.,step)[:,None]
  r=v-flow;a=g-ca*np.linalg.norm(r,axis=-1,keepdims=True)*r
  p+=dt*(v+.5*dt*a);v+=dt*a
 xyz=np.stack(sample_xyz);sp=np.stack(velocities)
 frames=np.int32(times)
 age=frames[:,None]-start
 ok=smooth((age+.013)/.797)*smooth((life-age)/4.1)*smooth((xyz[...,2]-.047)/.19)
 # Drops falling back onto the board come to rest there. Don't resume on the far side.
 from spec import BOARDS
 bx,by,h,ang,L=BOARDS[board]
 axial=(xyz[...,0]-bx)*np.cos(ang)+(xyz[...,1]-by)*np.sin(ang)
 side=abs((xyz[...,0]-bx)*np.sin(ang)-(xyz[...,1]-by)*np.cos(ang))
 end=(xyz[...,2]-(h+.024)<0)&(side<.305)&(axial>.012)&(axial<L)&(age>.01)&(sp[...,2]<0)
 ok[np.maximum.accumulate(end,axis=0)]=0
 # Small ellipsoids aligned with the drop velocity. Preserve volume of the parent sphere.
 k0=np.arange(26);phi=k0*(3.-np.sqrt(5.))*np.pi;z=(k0+.5)*(2./len(k0))-1.
 base=np.c_[np.cos(phi)*np.sqrt(1.-z*z),np.sin(phi)*np.sqrt(1.-z*z),z]
 tr=ConvexHull(base).simplices.copy()
 v1,v2,v3=base[tr].transpose(1,0,2)
 neg=np.sum(v1*np.cross(v2,v3),axis=-1)<0
 tr[neg]=tr[neg][:,[0,2,1]]
 tri=(tr[None]+np.arange(count)[:,None,None]*len(k0)).reshape(-1,3)
 w=unit(sp);x=unit(np.cross(w,[0,1,0]));y=np.cross(w,x)
 stretch=1.+.22*smooth((np.linalg.norm(sp,axis=-1)-1.2)/5.2)+.38*np.exp(-np.abs(age)*.854)
 r=radius[None,:]*np.maximum(.001,ok);s=(r/np.sqrt(stretch))[:,:,None]
 basis=np.stack([x*s,y*s,w*(stretch*r)[:,:,None]],-2)
 vertices=xyz[:,:,None,:]+base@basis
 assert np.all(np.isfinite(vertices))
 assert np.ptp(xyz,axis=(0,1)).max()<19
 alive=np.sum(r>.0001,axis=1)
 print('sizes',radius.min(),radius.max(),'count',count,'alive',max(alive),'peak volume ml',4.18879*np.sum(radius**3)*1e6,flush=True)
 print(list(zip(frames[::4].tolist(),alive[::4].tolist())),flush=True)
 np.savez_compressed(home/f'cast{k}.npz',frames=frames,vertices=vertices.reshape(len(frames),-1,3).astype('f'),tri=tri.astype('i'))
if __name__=='__main__':spray(444);spray(54)
