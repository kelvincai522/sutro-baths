"""Moving water beads on the hands and the wet side of a rolling forearm.
Work in the local FLIP basis, in metres, until the final placement."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from jets import ease
root=Path(__file__).resolve().parent

class Stroke:
 def __init__(self,k,c,first,last):
  self.k=k
  d=np.load(root/f'measure{k}.npz')
  arm=d['arm']
  self.fx=d['f']
  self.first=first
  self.last=last
  self.t=np.arange(first,last+1)
  self.origin=np.array([*c['origin'],0.])
  co,si=np.cos(c['angle']),np.sin(c['angle'])
  self.R=np.array([[co,-si,0.],[si,co,0.],[0.,0.,1.]])
  self.width=self.fx[1]-self.fx[0]
  self.dt=self.width/24.
  self.joints=(arm[:,:,:,3]-self.origin)@self.R
  self.vertices=np.float32((d['p']-self.origin)@self.R)
  # Follow a skin vertex by identity through the full cycle.
  self.jac=np.gradient(self.vertices,axis=0)/self.dt
  self.sk=d['sk']
  self.arm=arm
  l=np.load(root/f'level{k}.npz')
  self.fields=l['z']
  self.x=l['x'][0];self.y=l['y'][0]
  self.step=(l['x'][1]-self.x,l['y'][1]-self.y)
  self.zero=l['f'][0]
  self.epoch=c['start']+1
  self.end=c['end']+1
  self.grid=c
 def surface(self,field,p):
  u=(p[:,0]-self.grid['x0'])/self.grid['dx']-.5
  v=(p[:,1]-self.grid['y0'])/self.grid['dx']-.5
  return map_coordinates(field,[v,u],order=1,mode='nearest')
 def level(self,f,q):
  # Follow both the large swell and the wake already under each contact.
  w=q@self.R.T+self.origin
  loc=np.asarray(f)+np.zeros(len(w))
  u=(w[:,0]-self.x)/self.step[0];v=(w[:,1]-self.y)/self.step[1]
  return map_coordinates(self.fields,[loc-self.zero,v,u],order=1,mode='nearest')
 def phase(self,f):
  return ease(f,self.first-1.,self.first+6.)*ease(f,self.last+1.,self.last-7.)
 def envelope(self,f,p):
  it=np.clip((f-self.fx[0])/self.width,0,len(self.fx)-1).astype(int)
  core=self.joints[it,3]
  # Short lived pressure ridges behind each stroke spread out
  # further along the track than in front of the hands.
  xx=p[...,0]-core[...,0];yy=p[...,1]-core[...,1]
  return ease(xx,-2.48,-1.47)*ease(xx,1.58,1.03)*ease(abs(yy),1.19,.724)
 def palm(self,side):
  j=9 if side>0 else 16
  collar=self.joints[:,j]
  hand=self.sk[j,1]-self.sk[j,0]
  finger=collar+1.23*(self.arm[:,j,:,:3]@hand)@self.R
  elbow=self.joints[:,j-1]
  # Identify the hand by its moving proximity to the carpals. Reject
  # nearby fabric of the suit by requiring a good fit over time.
  score=np.zeros(self.vertices.shape[1])
  for v,c,h,e in zip(self.vertices[::19],collar[::19],finger[::19],elbow[::19]):
   a=h-c
   t=(v-c)@a/max(np.dot(a,a),1.e-5)
   dist=np.linalg.norm(v-(c+np.clip(t,0.,1.41)[:,None]*a),axis=1)
   score+=((t>-.81)&(t<1.65)&(dist<.075))
  mask=np.flatnonzero(score>len(self.fx[::19])*.77)
  assert len(mask)>79,(self.k,side,len(mask))
  return finger,mask
 def shedding(self,rng):
  # A bead separates tangent to the measured moving finger, then
  # decelerates under aerodynamic drag. The hand has a finite water load.
  events=[];hits=[]
  for s in (-1,1):
   finger,mask=self.palm(s)
   fingers=self.vertices[:,mask]
   surf0=self.level(self.fx,finger)
   clear=finger[:,2]-surf0
   out=np.flatnonzero((clear[1:]>0.)&(clear[:-1]<=0.))+1
   back=np.flatnonzero((clear[1:]<=0.)&(clear[:-1]>0.))+1
   print('Hand',s,len(mask),'rising',self.fx[out],'entry',self.fx[back],flush=True)
   load=0.
   for i in range(2,len(self.fx)-1):
    f=self.fx[i]
    if f<self.first-11 or f>self.last:continue
    v=fingers[i]
    above=v[:,2]-surf0[i]
    live=above>.012
    if not np.any(live):
     load=1.;continue
    wetnow=(above<.003).mean()
    load=load*np.exp(-self.dt/.181)+(1.-load)*wetnow*.639
    gate=float(ease(clear[i],-.13,.051))
    if not gate:continue
    n=rng.poisson(284.*load*self.dt*gate)
    if not n:continue
    selected=np.flatnonzero(live)
    lower=v[selected,2].min()
    prob=np.exp(-(v[selected,2]-lower)/.046)
    m=rng.choice(mask[selected],n,p=prob/prob.sum())
    frac=rng.random(n)-.5
    speed=self.jac[i,m]
    start=self.vertices[i,m]+speed*(frac*self.dt)[:,None]
    start[:,2]-=.0045
    uv=speed*rng.uniform(.57,.96,(n,1))+rng.normal((0.,0.,-.071),(.115,.171,.115),(n,3))
    radius=rng.lognormal(-6.109,.471,n).clip(.00037,.00438)*(.734+.429*load)
    launch=(f+frac*self.width-1)/24.
    events.append(np.c_[start,uv,radius,launch])
   for i in np.r_[out,back]:
    f=self.fx[i]
    if f<self.first-11 or f>self.last or i==len(self.fx)-1:continue
    vel=(finger[i+1]-finger[i-1])/(2*self.dt)
    v=np.linalg.norm(vel)
    if v<.48 or abs(vel[2])<.15:continue
    where=finger[i].copy()
    where[2]=surf0[i]
    # A secondary fan originates where the leading edge cuts the surface.
    # Different fragments of a single arc inherit one angular speed.
    forward=vel[:2]/max(.12,np.linalg.norm(vel[:2]));normal=np.array([-forward[1],forward[0]])
    entry=vel[2]<0.
    for j in range(rng.integers(3,7)):
     m=rng.integers(7,29)
     u=rng.uniform(-1.,1.)*np.pi*.641
     a=u+rng.normal(0.,.217,m)
     plane=np.cos(a[:,None])*forward+np.sin(a[:,None])*normal
     base=where+np.c_[plane*np.float32(rng.uniform(.027,.068,(m,1))),np.full(m,.006)]
     base+=rng.normal(.0,.007,base.shape)
     kick=np.clip(.397*v+.211*abs(vel[2]),.47,2.44)
     width=rng.uniform(.357,.882) if entry else rng.uniform(.22,.648)
     lateral=plane*(width*kick)*rng.normal(1.,.182,(m,1))
     lateral+=vel[None,:2]*(.184 if entry else .416)
     lift=kick*rng.normal(rng.uniform(.43,1.24),.118,m)
     uv=np.c_[lateral,lift]
     radius=np.clip(rng.lognormal(-6.011,.455,m),.00039,.00529)
     launch=(f-1)/24.+rng.uniform(-.003,.037)+rng.normal(.0,.005,m)
     events.append(np.c_[base,uv,radius,launch])
    hits.append((f,*where[:2],min(v,5.),entry))
  if not events:return None
  cloud=np.concatenate(events)
  x,u,r,t=cloud[:,:3],cloud[:,3:6],cloud[:,6],cloud[:,7]
  drag=np.clip(.163+.00146/r,.381,3.7)
  return (x,u,r,drag,t,np.arange(len(r)),np.zeros(len(r))),hits
