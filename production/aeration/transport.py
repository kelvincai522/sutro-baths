"""Time-dependent entrainment for the first underwater stroke of the hall.

Positions in metres, durations in seconds. A point carries its radius,
buoyant velocity, lateral oscillation and drag. Small pockets shed from
the skin stay with it for part of the catch. The resolved current takes
over in the near volume, with a skin velocity estimate outside the grid.
"""
import os,sys,time,hashlib,json
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import RegularGridInterpolator
base=Path(__file__).resolve().parent
root=base.parent
sys.path.insert(0,str(root))
import cling
A=433;B=504;TANK=root/'data'/'pearl_dive'
vconf=json.loads((TANK/'domain.json').read_text())
origin=np.r_[vconf['origin'],0.]
R=np.array([-1.,-1.,1.])
ramp=cling.ramp
unit=cling.unit
dt=1./24.

def envelope(f):
 return ramp(f,432.61,443.87)*ramp(f,504.36,485.14)
def exposure(f):return ramp(f,433.,445.44)*ramp(f,504.32,488.6)
def finger(w,h):
 return (w[:,h]>.5)&(w[:,h+1]<.2)

class Body:
 def __init__(self,source):
  src=np.load(root/'cypress'/'source.npz')
  self.bones=src['names'];self.kind=src['bodyW'].argmax(1)
  d=np.load(source)
  self.start=432.;self.end=490.
  self.v=d['p'][(d['f']>=self.start)&(d['f']<=self.end)].astype('d')
  assert self.v.shape==(233,19455,3)
  assert np.all(np.isfinite(self.v))
  self.sparse=np.unique(np.r_[np.arange(0,self.v.shape[1],5),np.flatnonzero(np.isin(self.kind,[9,16,12,19]))[1::4]])
 def locate(self,t):
  s=(np.clip(t,self.start,self.end)-self.start)*4.
  k=np.floor(np.minimum(s,231.)).astype('i')
  return k,s-k
 def point(self,t,idx):
  k,a=self.locate(t);x=self.v[k,idx]
  return x+(self.v[k+1,idx]-x)*a[...,None]
 def velocity(self,f,idx):
  return (self.point(f+.25,idx)-self.point(f-.25,idx))*48.
 def interface(self,f):
  # Take a damped local average of the velocity of the fabric or skin.
  idx=self.sparse
  c=self.point(f,idx);cts=self.velocity(f,idx)
  use=c[:,2]<.087
  tree=cKDTree(c[use]);rates=cts[use]
  def current(p):
   d,i=tree.query(p,k=2,distance_upper_bound=.193)
   k=d[:,0] < .193
   flow=np.zeros_like(p)
   if np.any(k):
    # Outside this band the previously resolved wake is the only source.
    mix=ramp(d[k,0],.193,.017)
    vel=.704*rates[i[k,0]]+.296*rates[np.where(np.isfinite(d[k,1]),i[k,1],i[k,0])]
    lim=np.maximum(np.linalg.norm(vel,axis=1)/2.54,1.)
    flow[k]=vel*(mix/lim)[:,None]
   return flow,d[:,0]
  return current
 def crossings(self,bones):
  z=self.v[:,:,2]
  i,j=np.nonzero((z[:-1]>.0)&(z[1:]<=.0)&np.isin(self.kind,bones)[None,:])
  u=z[i,j]/(z[i,j]-z[i+1,j])
  phase=self.start+.25*(i+u)
  pos=self.point(phase,j)
  # Stratify the surface in space and time. The tessellation of the fingers
  # should not determine the fraction of the entrained air assigned to them.
  _,keep=np.unique(np.floor(np.c_[pos[:,:2]/.009,phase/.18]),axis=0,return_index=True)
  phase,j,pos=phase[keep],j[keep],pos[keep]
  keep=(phase>442.9)&(phase<483.6)
  phase,j,pos=phase[keep],j[keep],pos[keep]
  kn=cKDTree(phase[:,None]).query(phase[:,None],min(76,len(phase)))[1]
  centre=np.median(pos[kn,:],axis=1)
  radial=pos-centre
  radial-=np.sum(radial*unit(self.velocity(phase,j)),axis=1)[:,None]*unit(self.velocity(phase,j))
  offset=np.linalg.norm(radial,axis=1)
  vel=self.velocity(phase,j)
  rate=np.sqrt(np.clip(-vel[:,2],.08,2.8))*(.22+.78*ramp(offset,.013,.060))
  return phase,j,unit(radial),rate/rate.sum()

def veil(rng,x):
 # Coherent patches of very fine background air and a few distinct trails.
 # The variation is anchored to each parcel at the beginning of the take.
 from scipy.ndimage import map_coordinates
 q=(x-[12.,43.,-.26])*np.array([1.76,3.53,5.2])
 values=np.zeros(len(x))
 for k,a in enumerate([.694,.27,.159]):
  values+=a*map_coordinates(rng.normal(size=(32,32,32)),(q*(2**k)+5.4*k).T,order=2,mode='grid-wrap')
 return ramp(values,-.634,.738)

class Haze:
 def __init__(self):
  d=np.load(base/'oldgas.npz')
  self.orig=d['p'].astype('d')
  self.z=d['gas'].astype('d')
  n=len(self.z);rng=np.random.default_rng(811017)
  self.phase=rng.uniform(-np.pi,np.pi,n)
  self.dir=rng.uniform(-np.pi,np.pi,n)
  self.cross=rng.uniform(.02,1.,n)
  self.rise=self.z*33.+.036
  density=veil(rng,d['v'])
  family=rng.random(n)
  weight=.129+.884*density**1.518
  weight*=np.where(family<.267+.572*density,.75+.264*rng.random(n),rng.uniform(.078,.442,n))
  self.factor=np.clip(weight*(.771+.253*ramp(self.z,.0073,.0014)),.035,1.)
  self.radius=self.z*self.factor
  # The staged base motion is preserved at both ends and progressively
  # replaced by advection near the moving hands. The ramp lasts many frames.
  self.p=self.orig[0].copy()
  self.carry=np.zeros((n,3),'d')
  self.relax=.118+.178*rng.random(n)
  self.osc=np.clip(4.88-.002/np.maximum(.0002,self.radius),.96,4.8)*2*np.pi
  self.vertical=np.interp(self.radius,[.0,.00012,.00025,.0006,.001,.0021,.0035,.006],[.0,.019,.051,.154,.224,.271,.245,.226])
 def step(self,f,water):
  t=dt*(f-432.)
  old=self.orig[f-432]
  strength=envelope(f)
  theta=self.phase+t*self.osc
  x=np.cos(theta);y=self.cross*np.sin(theta)
  # The horizontal oscillation becomes visible on deformable gas pockets.
  wobble=np.c_[x*np.sin(self.dir)-y*np.cos(self.dir),x*np.cos(self.dir)+y*np.sin(self.dir),.277*np.cos(2*theta)]
  vertical=np.c_[np.zeros((len(x),2)),self.vertical]
  wobble*= (.009+.091*ramp(self.radius,.00064,.00268))[:,None]
  drag=self.relax[:,None]
  ambient,_=water(self.p)
  drift=(1.-np.exp(-dt/drag))*(ambient-self.carry)
  self.carry+=drift
  rate=self.carry+wobble+vertical
  self.p+=rate*dt
  p=old+strength*(self.p-old)
  gain=1.+strength*(self.factor-1.)
  size=np.clip(-p[:,2]*9.65-.21,0.,1.)*self.z*gain
  size*=min(1.,f*.0476-19.945,21.737-.0387*f)
  return p,size,self.phase

def radii(rng,n,limit):
 # A fine population and a thin tail of larger bubbles. Power-law exponents
 # are used as a guide for fragment sizes, not a measured pool distribution.
 small=rng.random(n)<.709
 k=np.where(small,-.5,-2.38)
 r0=np.where(small,.000179,.00103)
 r1=np.where(small,.00103,limit)
 return ((r0**k)+rng.random(n)*(r1**k-r0**k))**(1./k)
class Film:
 def __init__(self,body):
  self.body=body
  rng=np.random.default_rng(24660173)
  families=[
   ('far hand',[16,15],1417,.00386),('near hand',[9,8],1664,.0038),
   ('kick',[19,18],1490,.003672),('neck',[5,4,20],432,.002926),
   ('shoulder',[7,6,14,13],577,.003233)]
  all_fields=[]
  for k,(name,ids,count,limit) in enumerate(families):
   t,j,ray,weighted=body.crossings(ids)
   sources=rng.choice(len(t),count,p=weighted)
   bins=np.repeat(sources,rng.integers(2,6,count))
   n=len(bins)
   born=t[bins]+rng.normal(0.,.052,n)
   patch=j[bins]
   line=unit(ray[bins]+rng.normal(0.,.218,(n,3)))
   scale=radii(rng,n,limit)
   phase=rng.uniform(0.,np.pi*2.,n)
   print(name,n,round(float(born.min()),2),round(float(born.max()),2),'diameter med mm',round(np.median(scale)*2000,2),flush=True)
   all_fields.append(np.c_[born,patch,line,scale,phase,np.full(n,k)])
  fields=np.vstack(all_fields)
  self.born=fields[:,0];self.patch=fields[:,1].astype('i')
  self.ray=fields[:,2:5];self.scale=fields[:,5];self.phase=fields[:,6]
  self.group=fields[:,7].astype('i')
  n=len(self.born)
  self.hold=np.clip(.017+rng.gamma(2.78,.018,n)-self.scale*3.32,.018,.152)
  self.release=self.born+self.hold/dt
  self.attached=rng.uniform(.0025,.0147,n)
  self.duration=np.clip(.27+rng.gamma(3.,.108,n)-self.scale*24.,.266,1.14)
  self.drag=.017+.065*rng.random(n)+self.scale*6.68
  self.slip=np.interp(self.scale,[.0,.000115,.00025,.0006,.001,.0018,.003,.006],[.0,.018,.058,.143,.222,.269,.25,.221])
  self.omega=2*np.pi*rng.uniform(2.2,5.3,n)
  self.wobble=.012+.096*ramp(self.scale,.00073,.00255)
  self.yaw=rng.uniform(0.,6.283,n);self.wing=rng.uniform(.01,1.,n)
  self.seed=np.arange(n)
  self.p=body.point(self.release,self.patch)+self.attached[:,None]*self.ray
  self.u=body.velocity(self.release,self.patch)*rng.uniform(.47,.826,(n,1))+self.ray*rng.uniform(.04,.38,(n,1))+rng.normal(0.,.031,(n,3))
  self.risen=np.zeros(n,dtype=bool)
 def step(self,f,water):
  age=(f-self.born)*dt
  live=np.flatnonzero((age>0)&(age<self.duration)&(~self.risen))
  p=np.zeros_like(self.p);s=np.zeros(len(p))
  stuck=live[f<=self.release[live]]
  p[stuck]=self.body.point(float(f),self.patch[stuck])+self.ray[stuck]*(self.attached[stuck]*ramp(age[stuck],0.,self.hold[stuck]))[:,None]
  moved=live[f>self.release[live]]
  if len(moved):
   i=moved
   x=self.p[i];v=self.u[i]
   time=np.clip(f-self.release[i],0.,1.)*dt
   # Integrate the exact linear response to ambient velocity over two
   # midpoint samples. A partially released packet uses its true age.
   for k in range(2):
    d=.5*time
    ambient,near=water(x+v*(d*.5)[:,None])
    phase=self.phase[i]+self.omega[i]*(age[i]-(3-2*k)*time*.25)
    wobble=np.column_stack([np.cos(phase)*np.sin(self.yaw[i])-np.sin(phase)*self.wing[i]*np.cos(self.yaw[i]),
       np.cos(phase)*np.cos(self.yaw[i])+np.sin(phase)*self.wing[i]*np.sin(self.yaw[i]),.19*np.cos(2*phase)])
    ambient+=wobble*self.wobble[i,None]
    ambient[:,2]+=self.slip[i]
    c=self.drag[i]
    decay=np.exp(-d/c)
    x+=ambient*d[:,None]+(v-ambient)*((1.-decay)*c)[:,None]
    v=ambient+(v-ambient)*decay[:,None]
   self.p[i]=x;self.u[i]=v
   p[i]=x
   self.risen[i[x[:,2]>-.009]]=True
  r=self.scale[live]*ramp(age[live],.0,.049)
  r*=ramp(self.duration[live]-age[live],.0,.193)
  r*=ramp(p[live,2],-.013,-.080)*exposure(f)
  s[live]=r
  return p,s,self.phase
def fluid(f,body):
 motion=body.interface(f-.5) if f<=491 else None
 current=cling.carriers(f,vconf) if 433<=f<=472 else None
 def sample(p):
  v,d=motion(p) if motion else (np.zeros_like(p),np.ones(len(p)))
  if current:
   field,strength=current((p-origin)*R)
   a=.872*strength[:,None]
   v=(1.-a)*v+a*field*R
  return v,d
 return sample

def bake(dest,body_path):
 dest.mkdir(parents=True,exist_ok=True)
 body=Body(body_path)
 fine=Film(body);gas=Haze()
 start=time.perf_counter()
 data=[]
 for f in range(A,B+1):
  water=fluid(f,body)
  prep=gas.step(f,water)
  shed=fine.step(f,water)
  p,r,phase=[np.concatenate([v,w],axis=0) for v,w in zip(prep,shed)]
  r=np.where(r>.000119,r,.0)
  if f%8==0:print(f,(r[:len(gas.z)]>0).sum(),(r[len(gas.z):]>0).sum(),round(time.perf_counter()-start,2),flush=True)
  assert r.min()>=0 and r.max()<.009 and np.isfinite(p).all()
  assert np.all(p[r>0,2]<-.01)
  data.append((p,r))
 n=len(gas.z)
 items=[]
 for k,(p,r) in enumerate(data):
  f=A+k
  j=np.flatnonzero(r>.0)
  if f==A:
   previous=np.zeros_like(p);previous[:n]=gas.orig[0]
   before=r
  else:previous,before=data[k-1]
  if f==B:
   following=np.zeros_like(p);following[:n]=gas.orig[-1]
   after=r
  else:following,after=data[k+1]
  left=np.where((before>0)[:,None],previous,p)
  right=np.where((after>0)[:,None],following,p)
  u=np.where((before*after>0)[:,None],.5,1.)*(right-left)
  # As the gates close, match the pre-existing shape-key derivatives.
  if f in (A,B):
   old=np.load(base/'oldgas.npz')
   values=old['values'];diff=old['d']
   vel=(values[2]-values[0])*.5 if f==A else values[-1]-values[-2]
   u[:n]=np.einsum('i,ijk->jk',vel,diff)
  ids=np.zeros_like(r)-1
  ids[n:]=fine.group
  record=np.c_[p[j],r[j],u[j],phase[j]+f*.154,ids[j],j].astype('f')
  assert np.max(np.linalg.norm(record[:,4:7],axis=1))<.553
  np.save(dest/(f'{f:04}.npy'),record)
  items.append([f,len(record),int((j>=n).sum()),round(float(np.sum(r*r)*np.pi),6)])
 (dest/'counts.json').write_text(json.dumps(items,indent=1))
 print('Maximum',max(x[1] for x in items),'Source',body_path,'time',round(time.perf_counter()-start,3),flush=True)
if __name__=='__main__':
 which=sys.argv[1] if len(sys.argv)>1 else 'survey'
 body=root/'paddling'/'field.npz' if 'new' in sys.argv else root/'cypress'/'final.npz'
 bake(base/which,body)
