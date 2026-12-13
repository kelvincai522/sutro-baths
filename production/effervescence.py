"""Build the trajectories of satellite droplets from the trajectories of hands and feet."""
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks
from spec import *
from math import pi,sin,cos
rng=np.random.default_rng(303019)
u=rng.uniform
all_points=[]
def add(p,v,r,t,cycle=0):
 good=((v[:,2]**2+19.62*(p[:,2]+.033))>0.)
 lifetime=(v[:,2]+np.sqrt(np.maximum(0.,v[:,2]**2+19.62*(p[:,2]+.033))))/9.81
 pts=np.c_[p,v,r,t,lifetime,np.broadcast_to(cycle,len(v))]
 all_points.append(pts[good&(lifetime>.044)])
def runnels():
 for k,info in enumerate(SLIDES):
  x,y,h,a,L=info
  w=.407 if k in [0,1] else .369
  def droplet(dx,dy,z,vx,vy,vz,radius,cycle):
   n=len(dx)
   p=np.stack((*local2world(info,dx+L,dy),z),axis=1)
   v=np.stack((cos(a)*vx-sin(a)*vy,cos(a)*vy+sin(a)*vx,vz),axis=1)
   add(p,v,radius,-cycle*u(0,1,n),cycle)
  # Breaking sheet at the exit lip
  n=1471
  dy=u(-w,w,n)
  droplet(u(.004,.027,n),dy,u(.134,.169,n),u(3.075,4.62,n),dy*.21+rng.normal(0,.189,n),rng.normal(.071,.189,n),u(.00131,.0065,n),u(.441,1.316,n))
  # Feathered skim where the sheet of water rejoins the tank
  n=4312
  dy=u(-w,w,n)
  v0=u(.43,1.86,n)**1.14
  droplet(np.clip(rng.normal(.818,.116,n),.521,1.11),dy,rng.normal(.003,.021,n),rng.normal(.788,.754,n),dy*.971+rng.normal(0,.51,n),v0,u(.00129,.00461,n)*np.clip(1.643-.56*v0,.62,1.39),u(.693,1.766,n))
  n=2116
  dy=u(-w,w,n)
  droplet(u(.699,1.029,n),dy,rng.normal(0,.026,n),u(.174,1.192,n),dy*.6+rng.normal(0,.315,n),u(.45,1.185,n),u(.00472,.01041,n),u(.687,1.375,n))
def swimming():
 for key in ['action','featured','longpool','southpool','saline','sun','deck']:
  data=np.load('geometry/perf/'+key+'_touch.npz')
  for i,(joints,kind) in enumerate(zip(data['p'],data['types'])):
   if kind in ['stand','seat','wade']:continue
   for j in [7,8,11,12]:
    q=joints[:,j]
    if q[:,2].min()>.14 or q[:,2].max()<-.135:continue
    vel=np.gradient(q,axis=0)*24.
    speed2=np.linalg.norm(vel[:,:2],axis=1)
    vz=vel[:,2]
    energy=(abs(vz)+.21*speed2)*np.exp(-(q[:,2]/.141)**2)
    for k in find_peaks(energy,distance=5,height=.294)[0]:
     sec=k/24
     if (key=='featured' and i==0 and sec<19.8) or (key=='featured' and i==1 and sec<32.136) or (key=='featured' and i==2 and sec<49.761):continue
     if key=='longpool' and i==20 and 18.<sec<24.41:continue
     if key=='action' and energy[k]>2.78:continue
     if not (0<q[k,0]<46.6 and 3.2<q[k,1]<81.3):continue
     dk=np.clip(energy[k],.12,5.314)
     n=int((4.65+13.*dk+14.15*dk**1.53)*u(.64,1.4))
     if n<6:continue
     shape=(n,3)
     delay=rng.normal(0,.024,n)
     p=q[k][None,:]+vel[k][None,:]*delay[:,None]+rng.normal(0.,[.046,.046,0],shape)
     p[:,2]=rng.normal(.01,.014,n)
     vel0=rng.normal(0,[.198+.145*dk,.198+.145*dk,0],shape)
     vel0[:,:2]+=vel[k,:2]*(.437 if vz[k]>0 else .219)
     vel0[:,2]=(.39+.367*dk)*u(.47,1.312,n)**1.42
     size=u(.0015,.00427,n)*min(1.43,.664+.241*dk)
     add(p,vel0,size,sec+delay+.018)
runnels()
print('Slide points',sum(map(len,all_points)),flush=True)
swimming()
array=np.array(np.concatenate(all_points),dtype='f')
print('Total',len(array),'points at',array[:,:3].min(axis=0),array[:,:3].max(axis=0))
np.save('geometry/ballistic.npy',array)
