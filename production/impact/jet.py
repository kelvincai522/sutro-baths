"""Break up the surface at the first board using the FLIP surface as the source.

Lengths are metres. Keep the solver's local coordinates for the entire
trajectory. The velocity and direction of the nearest surface inform each
strand. A corrugation releases a mixture of large, faster remnants and fine,
quickly decelerating spray. Nothing here changes the water below the swimmer.
"""
from pathlib import Path
import numpy as np
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree
from dataclasses import dataclass
from functools import lru_cache
import warnings
DIR=Path(__file__).resolve().parent
SRC=DIR.parent/'geometry'/'spray'/'detail_dive'
G=9.81
HZ=24.
BASE=416
END=472
TAU=np.pi*2
def unit(x):
 return x/np.maximum(1.e-11,np.linalg.norm(x,axis=-1,keepdims=True))
def move(p,v,drag,elapsed):
 # Analytic solution for a slug or drop exposed to linearized air friction.
 d=drag[...,None];t=elapsed[...,None]
 s=-np.expm1(-d*t)/d
 z=p+v*s
 u=v*(1.-d*s)
 z[...,2]-=(G/d*(t-s))[...,0]
 u[...,2]-=G*s[...,0]
 return z,u
def ease(x,a,b):
 y=np.clip((x-a)/(b-a),0.,1.);return y*y*(3.-2.*y)
def lines(x):
 s=np.eye(3)[abs(x).argmin(axis=-1)]
 e=unit(np.cross(x,s))
 return e,np.cross(x,e)
def nt(x):return np.expand_dims(x,-1)
def packed(f):
 data=np.load(SRC/('skin%04d.npz'%(f-1)))
 return [data[k] for k in ('p','tri','vel','foam')]
@dataclass
class Burst:
 origin: np.ndarray
 velocity: np.ndarray
 normal: np.ndarray
 mass: np.ndarray
 time: np.ndarray
 base: np.ndarray
 phase: np.ndarray
 shear: np.ndarray
 width: np.ndarray
 life: np.ndarray
 air: np.ndarray
 n: np.ndarray
 wet: np.ndarray
 def __len__(self):return len(self.origin)
def source(rng,log=False):
 s=np.load(SRC/'spray.npy').astype(float)
 f=np.rint(s[:,7]*HZ+1).astype(int)
 origins=[];raw=[];local=[];normals=[];sizes=[];times=[];wet=[];whites=[]
 for k in np.unique(f):
  p,j,u,fo=packed(k);ids=np.flatnonzero(f==k)
  m=s[ids];n=len(m)
  if n<4 or len(p)==0:continue
  d=cKDTree(p)
  # Find patches in space and flow, restricted to one solver output step.
  _,near=d.query(m[:,:3],k=min(6,len(p)))
  # Core velocities, before a crest starts breaking up.
  vel=np.mean(u[near],axis=1)
  normals_here=np.cross(p[j[:,1]]-p[j[:,0]],p[j[:,2]]-p[j[:,0]])
  normal=np.zeros_like(p)
  for idx in j.T:np.add.at(normal,idx,normals_here)
  normal=unit(normal)
  d0=np.c_[m[:,:3],.038*vel]
  cnt=max(1,min(int(np.sqrt(n)*1.046+.5),int(n/25)))
  with warnings.catch_warnings():
   warnings.simplefilter('ignore',UserWarning)
   lab=kmeans2(d0,cnt,iter=8,minit='++',seed=rng,missing='warn')[1] if cnt>1 else np.zeros(n,int)
  for b in np.unique(lab):
   ii=np.flatnonzero(lab==b)
   if len(ii)<3:continue
   # Midpoint of one wetted strip. Pick an actual occupied cell, never a
   # new projection on a flat circle at the impact site.
   mid=d0[ii].mean(axis=0)
   chosen=ii[np.argmin(((d0[ii]-mid)**2).sum(1))]
   neighbours=near[ii].ravel()
   sm=normal[near[chosen]].mean(axis=0)
   q=m[chosen,:3]*.74+mid[:3]*.26
   if q[2]<-.02:continue
   w=m[ii,3:6].mean(0)
   actual=.536*vel[chosen]+.464*vel[ii].mean(axis=0)
   if sm@w<0:sm=-sm
   sz=np.std(m[ii,:3],axis=0)
   mass=np.sum((m[ii,6]*1.e3)**3)
   origins.append(q);raw.append(w);local.append(actual);normals.append(unit(sm))
   sizes.append(mass)
   times.append((k-1)/HZ)
   whites.append(np.clip(np.mean(fo[neighbours]),0.,1.))
   wet.append(len(ii))
 a,w,h,n,mass,tc,amount,air=map(np.array,(origins,raw,local,normals,sizes,times,wet,whites))
 K=len(a)
 # The sub-grid tracer cache includes a separate isotropic ejection velocity.
 # Work back to the carrier field and add only a coherent normal impulse
 # shared within a strand. This leaves the falling sides much quieter.
 w[:,2]-=1.017
 v=.595*h+.405*w
 v*=nt(rng.uniform(.946,1.082,K))
 original=v.copy()
 delta=unit(n*.82+unit(v)*.21)
 dv=np.clip(rng.gamma(1.88,.219,K),.028,1.138)*(.697+.303*air)
 imp=dv*ease(v[:,2],.03,1.72)*(.53+.47*ease(a[:,2],.85,.07))
 v+=nt(imp)*delta
 # Thin, fast tips at the first contact and heel emergence.
 crown=ease(tc*HZ+1,430.,425.)*ease(a[:,2],.405,.053)
 v[:,2]+=rng.gamma(2.13,.179,K)*(.31+.69*crown)
 v+=nt(crown)*unit(np.c_[n[:,:2],np.zeros(K)])*nt(rng.uniform(.082,.521,K))
 # Let the flow itself set the principal direction, including skew in y.
 v[:,2]=np.clip(v[:,2],-.611,5.74)
 ax=unit(v)
 tang1,tang2=lines(ax)
 phase=rng.uniform(-np.pi,np.pi,K)
 sheardir=np.cos(nt(phase))*tang1+np.sin(nt(phase))*tang2
 shift=rng.uniform(-.012,.013,K)
 # Advance the surface position to the detachment time in the same units.
 a+=original*nt(shift)
 tc+=shift
 lively=np.clip(rng.gamma(1.36,.738,K),.047,3.26)
 mean=.001385*np.clip((mass/(amount*20.))**.186,.712,1.39)
 mean*=rng.uniform(.773,1.268,K)
 mean*=.849+.16*np.sqrt(lively)
 tail=ease(a[:,2],1.41,.27)
 mean*=.895+.105*tail
 # Limit the mass shed from patches with little kinetic energy.
 scale=np.clip(.23+np.linalg.norm(v,axis=1)*.31,.232,1.29)
 width=np.clip(.00336+.0057*(mass/1464.)**.331*np.sqrt(lively),.0028,.0181)
 life=.027+.018*rng.random(K)+.031*(width/.0086)**1.5
 life*=np.clip(np.linalg.norm(v,axis=1)*.35,.59,1.23)
 N=np.maximum(2,np.rint(amount*(.193+.644*lively**.716)*scale)).astype(int)
 yes=(width>.0057)&(life>.046)&(np.linalg.norm(v,axis=1)>1.16)&(a[:,2]>-.013)
 if log:
  print('patches',K, 'visible strands',yes.sum(),'mass raw',mass.sum(), 'ballistic grains',N.sum(),'dt',life.min(),life.max())
 return Burst(a,v,n,mass,tc,mean,phase,sheardir,width,life,air,N,yes)
def launches(b,rng):
 # Correlated flight including intermittent thin branches and breakup
 # along the rim. Radius follows a broad gamma mixture. Individual
 # satellites receive a small capillary-scale transverse velocity.
 it=np.repeat(np.arange(len(b)),b.n)
 N=len(it)
 rz=rng.gamma(3.18,1/3.18,N)
 r=np.clip(b.base[it]*rz,.00024,.00584)
 ax=unit(b.velocity)
 e=b.shear;g=np.cross(ax,e)
 h=rng.beta(1.36,1.17,N)
 p0=b.phase[it]
 ang=p0+np.where(rng.random(N)>.716,1.,-1.)*rng.normal(.432,.553,N)
 lateral=e[it]*nt(np.cos(ang))+g[it]*nt(np.sin(ang))
 # Shorter waves develop along the moving ligament. Give the two
 # sides of a collapsing strip different directions, lengths and drag.
 lobes=np.sin(5.53*h+p0)+.41*np.cos(14.32*h-.54*p0)
 lobe2=np.cos(h*6.61+.61*p0)
 turn=.093*lobes+.16*rng.standard_normal(N)
 cap=np.sqrt(.0724/(998.*r))
 # Progress across the length of the departing rim.
 lag=(.5-h)*np.clip(.41*b.life[it],.016,.046)
 lag+=rng.normal(0.,.0037,N)
 start=b.time[it]+lag
 attack=(1.09+.173*(h-.5)+.047*lobe2)
 mean=b.velocity[it]
 p=b.origin[it]+mean*nt(.71*lag)
 p+=nt(b.width[it])*((nt(lobes)*.63+nt(rng.normal(0,.192,N)))*e[it]+nt(lobe2)*.38*g[it])
 p+=ax[it]*nt(.0147*(h-.5))
 p+=rng.normal(0.,.0029,(N,3))
 speed=np.linalg.norm(mean,axis=1)
 factor=(.63+.084*speed)*cap
 v=mean*nt(attack)+nt(.083*lobes+.058*speed*lobe2)*e[it]+nt(.115*lobe2)*g[it]
 v+=lateral*nt(turn+.71*factor)
 v+=rng.standard_normal((N,3))*nt((.075+.381*cap)*(.792+.21*abs(lobes)))
 v[:,2]+=np.clip(rng.gamma(1.36,.157,N)-.076,-.076,.872)
 v[:,2]=np.minimum(v[:,2],6.18)
 drag=np.clip(.20+.00117/r,.402,3.8)
 # Leave a portion of the mass in the connecting threads at first.
 spin=np.minimum(.99,.33+.43*abs(lobes))
 wait=b.wet[it]*(.145+.247*spin)*b.life[it]
 return p,v,r,drag,start,it,wait
def sample(src,f):
 p,v,r,d,t,ix,wait=src
 age=(f-1.)/HZ-t
 live=np.flatnonzero((age>-.003)&(age<1.54))
 s=age[live]
 pos,u=move(p[live],v[live],d[live],s)
 z=pos[:,2]
 # Soft changeover near a falling fragment through the water.
 radius=r[live]*(.48+.52*ease(s,wait[live]*.25,.012+wait[live]))
 radius*=ease(z,-.028,.027)
 radius*=1.-.205*ease(s,.238,.47)*ease(-u[:,2],.49,1.76)
 radius*=min(1.,max(0.,(473-f)*.128))
 keep=(radius>.00011)
 rows=live[keep]
 return np.column_stack((pos[keep],u[keep],radius[keep],np.maximum(.0,s[keep]),rows+391871,ix[rows]))
if __name__=='__main__':
 rng=np.random.default_rng(72398219)
 b=source(rng,True)
 src=launches(b,rng)
 for f in range(416,473):
  vals=sample(src,f)
  if len(vals):
   high=vals[:,2]>.23
   print('%d %5d high %5d z %.2f %.2f, vol %.1f cm³'%(f,len(vals),high.sum(),*np.quantile(vals[:,2],[.97,1.]),np.sum(vals[:,6]**3)*np.pi*4/3*1e6))
