"""Inertial arcs from resolved rock impacts. Sites live from contact to landing."""
import numpy as np
from pathlib import Path
import sys
from scipy.ndimage import map_coordinates
D=Path(__file__).resolve().parent
def band(x,u,v):
 k=np.clip((x-u)/(v-u),0,1)
 return k*k*(3.-2.*k)
def build(key):
 root=D/key
 top=np.load(D/'bottom.npz')['raw']
 data=np.load(root/'maps'/'shell.npz')
 x,y=data['x'][0],data['y'][0]
 ds=.06325
 fog=np.random.default_rng(5623571)
 def at(p,frame):
  return map_coordinates(frame,np.stack([(p[:,1]-y)/ds,(p[:,0]-x)/ds]),order=1,mode='nearest')
 final=[]
 for f,x0,y0,z0,u,v,nx,ny,normal,up,water,rupture in np.load(root/'pulse.npy').astype(float):
  # Footage shows individual outbursts where the advancing sheet
  # meets the rock. The return flow only yields much smaller drops.
  impulse=max(.15,.27*np.hypot(u,v)+.71*max(0.,normal)+.36*min(2.97,up))
  if normal<.07:impulse*=.62
  if impulse<.524:continue
  strength=min(1.,rupture*1.39)*band(impulse,.526,1.654)
  j=fog.poisson(61.5*strength)
  if j==0:continue
  center=np.array([x0,y0,z0])
  # Strong incoming motion deflects outward at impact. Spread is
  # correlated in finite fans and across the length of each fan.
  xn=np.array([nx,ny]);tangent=np.array([-ny,nx])
  sheets=max(1,round(fog.uniform(1.1,2.3)*j**.311))
  rows=fog.integers(0,sheets,j)
  linear=fog.uniform(-1.,1.,j)
  theta=fog.uniform(-1.36,1.36,sheets)[rows]+fog.uniform(.22,.548)*linear
  drag=fog.uniform(.172,.507,sheets)[rows]
  blast=fog.uniform(.437,1.39,sheets)[rows]*np.clip(1.117+fog.normal(0.,.167,j)-.174*linear**2,.42,1.428)
  P=np.tile(center,(j,1))
  P[:,:2]-=fog.uniform(.027,.099,(j,1))*xn
  P[:,:2]+=np.expand_dims(.143*linear+fog.normal(.0,.024,j),1)*tangent
  P[:,2]+=fog.uniform(-.016,.056,j)
  wave=.294*np.array([u,v])
  U=wave-impulse*(np.cos(theta)*drag)[:,None]*xn+impulse*(np.sin(theta)*.66)[:,None]*tangent
  U+=fog.normal(0.,.176,(j,2))
  V=np.column_stack((U,np.minimum(3.46,impulse*blast+.115*up)))
  rad=np.clip(fog.lognormal(-4.856,.647,j),.00131,.0267)
  rad*=1.119-.101*V[:,2]
  mist=fog.random(j)<.154
  rad[mist]*=-2.75
  k=(.294+.0031/np.maximum(.0007,np.abs(rad))).clip(.332,3.66)
  k[mist]=fog.uniform(2.4,4.21,mist.sum())
  birth=f+fog.uniform(-.57,.456,sheets)[rows]+fog.normal(0.,.119,j)
  final.append(np.c_[P,V,rad,k,birth])
 a=np.vstack(final)
 start=a[:,:3];speed=a[:,3:6];radius=a[:,6];k=a[:,7];birth=a[:,8]
 print('Created',len(a),'droplet seeds',flush=True)
 gravity=np.array([0.,0.,-9.80665])
 wind=np.array([1.327,.224,0.])
 def flight(idx,t):
  d=k[idx,None]
  drift=wind+gravity/d
  disp=(1.-np.exp(-d*t[:,None]))/d
  return start[idx]+t[:,None]*drift+disp*(speed[idx]-drift)
 catalog=[]
 alive=np.ones(len(birth),bool)
 for f in range(-2,291):
  surface=np.load(root/'sea'/('r%+04d.npy'%f))[:,:,0].astype('f')
  age=(f-birth)/24.
  ix=np.flatnonzero((age>-.004)&(age<1.07)&alive)
  t=age[ix]
  p=flight(ix,t)
  ground=at(p,top);water=at(p,surface)
  dist=p[:,2]-np.maximum(water,ground)
  wet=dist<-.023
  dead=wet&(t>.037)
  alive[ix[dead]]=False
  volume=band(dist,-.017,.063)*band(t,-.005,.034)
  r=radius[ix]*volume*(1.-.731*band(t,.107,.426))
  mask=abs(r)>.00041
  catalog.append((ix[mask],p[mask],r[mask]))
 # Keep indices identical through flight and a zero-radius motion guard
 # either side of each exposure. Idle sites may move only at zero radius.
 slots=np.full(len(birth),-1,'i')
 peak=max(len(i[0]) for i in catalog)
 budget=((3*peak+511)//512)*512
 free=np.full(budget,-20,'i');occupied=np.full(budget,-1,'i')
 record=[];count=0
 for n,(idx,P,rad) in enumerate(catalog):
  a=np.zeros((budget,4),'f');a[:,0]=-51.;a[:,1]=-27.;a[:,2]=-3.
  unresolved=idx[(slots[idx]<0)|(occupied[slots[idx]]!=idx)]
  take=np.flatnonzero(free<n-2)[:len(unresolved)]
  slots[unresolved]=take
  occupied[take]=unresolved;free[slots[idx]]=n
  # Prevent sprites appearing after an intervening surface collision.
  a[slots[idx],:3]=P;a[slots[idx],3]=rad
  if len(record):
   b=record[-1];seen=(a[:,3]!=0);prev=(b[:,3]!=0)
   new=seen&~prev;old=prev&~seen
   b[new,:3]=a[new,:3]
   a[old,:3]=b[old,:3]
   moving=seen&prev
   vel=np.linalg.norm(b[moving,:3]-a[moving,:3],axis=1)
   assert np.max(vel,initial=0.)<.196
  record.append(a);count=max(count,int(slots[idx].max(initial=-1))+1)
 size=((count+511)//512)*512
 print('Peak',peak,'slots',count,'budget',budget,'width 512 height',size//512,flush=True)
 for f,a in enumerate(record,-2):
  pack=a[:size].copy().reshape(-1,512,4);pack[:,:,3]+=.5
  if f%24==0:print(f,np.sum(pack[:,:,3]!=.5),flush=True)
  np.save(root/'sea'/('p%+04d.npy'%f),pack)
if __name__=='__main__':build(*sys.argv[1:])
