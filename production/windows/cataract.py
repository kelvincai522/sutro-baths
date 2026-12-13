"""Eulerian to Lagrangian transfer at breaking crests and the old seawall.
Birth sites are importance sampled from the compression term at each time
step. Small ensembles follow nearby trajectories under drag and gravity.
Particles sink back into the computed surface. Reuse storage only after
two empty samples to avoid long tails in the shutter interval.
"""
import numpy as np,cv2,time,sys
from pathlib import Path
cv2.setNumThreads(1)
d=Path(__file__).resolve().parent/'ground'/'reef'
s=d/'sheet';out=d/'spray';out.mkdir(exist_ok=True)
p=np.load(s/'grid.npz'); xx=p['x'];yy=p['y']
bed=np.load(d/'bed.npz')
def clip(x):return np.clip(x,0.,1.)
def ease(x,a,b):
 q=clip((x-a)/(b-a));return q*q*(3.-2.*q)
def points(a,x,y,u,v):
 # Bilinear image sample from a non-uniform domain.
 ii=np.interp(x,u,np.arange(len(u))).astype('f')
 jj=np.interp(y,v,np.arange(len(v))).astype('f')
 # OpenCV remap limits each individual dimension to 32766
 n=len(ii);r=(-n)%193
 i0=np.pad(ii,(0,r)).reshape(-1,193)
 j0=np.pad(jj,(0,r)).reshape(-1,193)
 return cv2.remap(a,i0,j0,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).ravel()[:n]
def domain():
 bx,by=np.meshgrid(xx,yy)
 return points(bed['z'],bx.ravel(),by.ravel(),bed['x'],bed['y']).reshape(bx.shape)
base=domain()
def field(f):
 if f>=-2:return np.maximum(base,np.load(s/('sea%+04d.npy'%f))[:,:,0].astype('f'))
 return np.maximum(base,1.012)
# Importance, packets, launch state.
def group(f,cap,g):
 z=np.load(s/('seed%+04d.npy'%f))
 i,j,x,y,eta,h,u,v,rise,speed,c,em,gx,gy=z.T
 land=ease(h,2.19,.231)
 # Visibility and range. Keep all the visible field, including both end
 # handles, when fitting the count to each frame.
 t=(f-1.)/287.
 cx=-30.89-42.13*t+22.97*t*t;cy=-87.71+68.42*t+11.863*t*t
 yaw=np.deg2rad(1.56+8.44*t+53.46*t*t-17.19*t**3)
 dist=np.sqrt((x-cx)**2+(y-cy)**2+12.7**2)
 forward=(x-cx)*np.sin(yaw)+(y-cy)*np.cos(yaw)
 lateral=np.abs((x-cx)*np.cos(yaw)-(y-cy)*np.sin(yaw))
 margin=forward-.838*lateral
 view=ease(margin,-33.,1.)*ease(forward,-24.,6.)
 importance=(.093+view*.91)*(.43+1.016*ease(dist,165.,20.))*(.167+1.62*land+.611*ease(eta,1.614,3.71))
 vig=ease(rise,-.131,1.142)
 weights=(.226+vig)*em**1.375*(.14+.387*ease(c,.177,3.63)+.443*ease(speed,.72,2.411))*importance
 n0=min(cap,round((np.sum(weights)*.216+71.2)*cap/1076.))
 if n0<3:raise ValueError(f)
 p=weights.astype('d');p/=p.sum()
 sel=g.choice(len(p),n0,p=p)
 a=z[sel]
 i,j,x,y,eta,h,u,v,rise,speed,c,em,gx,gy=a.T
 land=ease(h,2.19,.231)
 depth=ease(h,.173,1.131)
 slope=np.sqrt(gx*gx+gy*gy)
 nx=-gx/(.001+slope);ny=-gy/(.001+slope)
 along=u*nx+v*ny
 # Part of the bore momentum is turned up as a jet. The tip of the
 # breaker keeps moving over the slower water in front.
 strike=ease(c,.427,3.7)*ease(rise,.36,3.579)+.124*ease(em,.82,2.641)
 wave=clip((np.sqrt(9.81*h)-along+1.018)*.125)*8.
 advance=wave*(.62+.51*g.random(n0))*ease(slope,.06,.653)*ease(rise,.491,3.411)
 advance*=1.-.794*land
 # A plume near the shore turns back toward the sea. Behind the lip the
 # new drops start with the local water velocity.
 u1=u*(.728-.245*land)+advance*nx
 v1=v*(.728-.245*land)+advance*ny
 speedup=.732+(g.random(n0)**2)*.716
 roll=clip((eta-.463)*.653)
 jets=(1.112+.929*np.sqrt(np.maximum(.0,np.minimum(rise,11.48)))+.34*speed+.67*land)*speedup
 jets+=strike*(1.482*land+.695*roll)+.28*ease(eta,1.39,3.19)
 jets*=.68+.32*ease(rise,-.31,1.984)
 jets=np.minimum(8.95,jets)
 # Randomize within a space-time cell. This preserves some coherence
 # around the core of each launch.
 start=np.column_stack((x,y,eta))
 start+=g.normal(size=start.shape)*(.071,.076,.097)
 vel=np.column_stack((u1,v1,jets)).astype('f')
 vel+=g.normal(size=vel.shape)*(.486,.403,.257)
 vol=(.721+.354*ease(eta,.42,2.27)+.321*land)
 n=g.integers(8,19,n0)
 k=np.repeat(np.arange(n0),n)
 count=len(k)
 dt=(g.uniform(-.48,.515,n0)[k]+g.normal(scale=.076,size=count))/24.
 p=start[k]
 # Airborne parcels and individual drops are treated separately.
 kind=(g.uniform(size=count)<.176)
 kind2=(g.uniform(size=count)<.15)&(~kind)
 jitter=g.normal(size=p.shape)
 jitter*=np.column_stack((np.full(count,.093),np.full(count,.092),np.full(count,.085)))
 p+=jitter
 p[:,2]+=.023
 v=vel[k]+g.normal(size=p.shape)*(.79,.84,.916)
 v[:,2]*=np.where(kind,1.248,1.)
 v[:,2]=np.clip(v[:,2],.451,9.6)
 time0=(.781+g.random(count)*.248)
 drag=np.where(kind,g.uniform(1.28,2.633,count),g.uniform(.108,.643,count))
 dispersion=np.where(kind,1.187,.824)*g.normal(size=count)
 v[:,0]+=dispersion*.31
 v[:,1]-=dispersion*.514
 # Small particle drag increases the degree of wind carriage.
 wind=np.column_stack((np.full(count,1.487),np.full(count,-.618),np.zeros(count)))
 r=g.lognormal(mean=-3.876,sigma=.537,size=count)*vol[k]
 r=np.clip(r,.0051,.0553)
 r[kind]=g.uniform(.061,.154,kind.sum())*vol[k[kind]]
 r[kind2]=g.uniform(.004,.013,kind2.sum())
 maxlife=(.257+.198*v[:,2])*time0
 maxlife[kind]=np.minimum(1.514,maxlife[kind]*1.34)
 return np.column_stack((p,v,np.full(count,f)+dt*24.,drag,maxlife,r,kind)).astype('f')
def ballistic(state,f):
 t=(f-state[:,6])/24.
 r=state[:,9]
 mist=state[:,10]
 tau=state[:,7]
 damp=-np.expm1(-tau*t)/tau
 vel=state[:,3:6]
 terminal=-9.80665/tau
 q=state[:,:3]+vel*damp[:,None]
 q[:,0]+=1.768*(t-damp);q[:,1]-=.687*(t-damp)
 q[:,2]+=terminal*(t-damp)
 # Aerated spray packets expand as the larger beads fall out of them.
 a=ease(t,-.022,.071)*ease(t/state[:,8],1.,.655)
 rad=r*a*(1.+mist*(.027+t*.76)-.625*t*(1.-mist))
 return q,rad,t
def simulate(first=-49,last=290,cap=901,capacity=192512):
 start=time.monotonic()
 g=np.random.default_rng(7159045)
 state=np.zeros((capacity,11),'f')
 active=np.zeros(capacity,'?')
 idle=np.full(capacity,8,'i')
 old=np.zeros((capacity,4),'f')
 old[:,2]=-8.91
 available=0; stats=[]
 for f in range(first,last+2):
  launched=group(f,cap,g)
  slots=np.flatnonzero((~active)&(idle>=2))
  if len(launched)>len(slots):
   good=g.choice(len(launched),len(slots),replace=False)
   print('limit %d wants %d available %d'%(f,len(launched),len(slots)),flush=True)
   launched=launched[good]
  slots=slots[:len(launched)]
  state[slots]=launched
  active[slots]=True;idle[slots]=0
  old[slots,:3]=launched[:,:3]-.027*launched[:,3:6]
  old[slots,3]=0.
  if f>=-1:
   np.save(out/('spindrift%+04d.npy'%(f-1)),old)
  ks=np.flatnonzero(active)
  S=state[ks]
  xyz,r,t=ballistic(S,f)
  land=field(min(f,291))
  level=points(land,xyz[:,0],xyz[:,1],xx,yy)
  clearance=xyz[:,2]-level
  end=(t>S[:,8])|((clearance<-.128)&(t>.108))|(xyz[:,2]<-.51)
  wet=ease(clearance,-.062,.093)
  r*=wet
  r[end]=0.
  r*=1.-2.*S[:,10]
  active[ks[end]]=False
  idle[~active]+=1
  old[ks,:3]=xyz;old[ks,3]=r
  n=np.count_nonzero(r)
  heights=xyz[r!=0.,2]
  stat=[f,len(launched),len(ks),n,(r<0.).sum(),heights.max(),np.quantile(heights,.99),np.sum(np.pi*r**2)]
  stats.append(stat)
  if f%24==0 or f==first:
   print('frame %+04d born %d cells %d above %d mist %d highest %.2f 99th %.2f m footprint %.2f m2 elapsed %.1fs'%(*stat,time.monotonic()-start),flush=True)
 np.save(out/'stats.npy',np.array(stats))
 print('peaks',np.max(stats,axis=0),flush=True)
if __name__=='__main__':simulate(*map(int,sys.argv[1:]))
