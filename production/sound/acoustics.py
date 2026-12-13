"""Place sound sources and the listener on the baked Blender trajectories.
For each sound, invert retarded propagation time at the left and right capsules.
A three-dimensional stereo pair feeds the early and late reflection buses.
"""
from rack import *
from functools import lru_cache
from scipy.interpolate import CubicSpline
import numba as nb
import sys
sys.path.insert(0,str(ROOT.parent))
from spec import SLIDES,BOARDS,BOUNCE,local2world,RING_Y,DROP
from secondary import secondary
GEOM=ROOT.parent/'geometry'
PERF=GEOM/'perf'
CAM=np.load(GEOM/'sub7.npy').astype(float)
MOTION_TIMES=np.arange(1441,dtype='d')/24.
POS=CubicSpline(MOTION_TIMES,CAM[:,:3],axis=0)
CAMERA=CubicSpline(MOTION_TIMES,CAM,axis=0)
@lru_cache(None)
def cast(series):
 with np.load(PERF/(series+'_touch.npz')) as parts:return parts['p'],parts['types'],parts['names']
def subject(tag,n,part):
 j=cast(tag)[0][n,:,part]
 spline=CubicSpline(MOTION_TIMES,j,axis=0)
 return lambda t:spline(np.clip(t,0,60))
def syncpos(series,seed):
 library=json.loads((PERF/(series+'.json')).read_text())['people']
 k=next((k for k,v in enumerate(library) if v['seed']==seed),None)
 if k is None:return
 file=PERF/(series+'.npz')
 with np.load(file) as f:
  prefix=str(k)+'_'
  times=(f[prefix+'fr']-1)/24.
  pos=f[prefix+'loc']+[0,0,.4]
  return CubicSpline(times,pos,axis=0)
def eye(t):
 c=CAMERA(np.clip(t,0.,60.))
 b=np.deg2rad(c[...,3])
 return c[...,:3],np.stack((np.cos(b),-np.sin(b),np.zeros_like(b)),axis=-1),np.stack((np.sin(b),np.cos(b),np.zeros_like(b)),axis=-1)
def angle(at,pos):
 listener,right,forwards=eye(at)
 rel=(pos(at) if callable(pos) else np.asarray(pos))-listener
 dist=np.linalg.norm(rel,axis=-1)
 rel/=np.maximum(.003,dist)[...,None]
 return dist,np.sum(rel*right,axis=-1),np.sum(rel*forwards,axis=-1)
def distancelevel(d,falloff=.863):
 return 10.*np.log10((5.**2+1.87**2)/(d*d+1.87**2))*falloff
@nb.njit(cache=True,fastmath=True)
def insert(dst,channel,x,first,spans,amplitudes,offset):
 # Time is in sample units. The cubic interpolator is evaluated between
 # pairs of adjacent trajectory samples, including motion of the listener.
 length=len(x)
 for k in range(1,len(spans)):
  t0=spans[k-1];t1=spans[k]
  lo=max(0,int(math.ceil(t0)));hi=min(len(dst),int(math.ceil(t1)))
  if hi<=lo or t1<=t0:continue
  r=1./(t1-t0)
  s0=first[k-1];sd=(first[k]-s0)*r
  for j in range(lo,hi):
   u=(j-t0)
   v=s0+u*sd
   i=int(math.floor(v))
   if i<1 or i+2>=length:continue
   f=v-i
   gain=0.
   for a in range(x.shape[1]):
    level0=amplitudes[k-1,a]+u*r*(amplitudes[k,a]-amplitudes[k-1,a])
    a0=x[i-1,a];a1=x[i,a];a2=x[i+1,a];a3=x[i+2,a]
    value=a1+.5*f*(a2-a0+f*(2*a0-5*a1+4*a2-a3+f*(3*(a1-a2)+a3-a0)))
    gain+=value*level0
   dst[j,channel]+=gain
def reflect(q,axis,b):
 p=np.copy(q)
 p[...,axis]=2*b-q[...,axis]
 return p
def pressure(time,source,medium,precision=.96):
 speed=1460. if medium=='water' else 343.
 ctime=np.asarray(time)
 tx=ctime+np.linalg.norm(source-POS(np.clip(ctime,0.,60.)),axis=-1)/speed
 listener,lateral,forward=eye(tx)
 rel=source-listener
 dist=np.linalg.norm(rel,axis=-1)
 out=ctime+dist/speed
 rel=rel/np.maximum(.001,dist)[:,None]
 pan=np.sum(lateral*rel,1)
 front=np.sum(forward*rel,1)
 return out,dist,pan,front
def at_peak(x,db_,dt=.082):
 n=samples(dt)
 if len(x)<n:m=rms(x)
 else:
  # overlapping integration window
  a=np.mean(x**2,axis=1,dtype='d') if x.ndim==2 else x**2
  z=np.r_[0.,np.cumsum(a,dtype='d')]
  m=np.sqrt(((z[n:]-z[:-n])/n).max())
 return np.float32(db(db_)/max(.0000001,m))*x
class Hall:
 def __init__(self,tag):
  self.direct=stereo()
  self.early=stereo()
  self.send=stereo()
  self.tag=tag
  self.log=[]
 def place(self,at,src,y,v,*,tag='',medium='air',width=.24,reflections=0,send=.45,falloff=.854,normalize=True,diffuse=False,dt=.0812):
  if len(y)<9:return
  at=float(at)
  if at>=60. or at+sec(y)<-.27:return
  if normalize:y=at_peak(y,v,dt)
  else:y=y*db(v)
  m=y.copy() if y.ndim==1 else np.mean(y,axis=1)
  side=(y[:,0]-y[:,1])*.5*width if y.ndim==2 and y.shape[1]==2 else np.zeros_like(m)
  base=lp(m,2560,2);top=m-base
  streams=np.ascontiguousarray(np.stack((base,top,side),1),'f')
  hz=60 if len(y)<S*6 else 48.
  ticks=np.linspace(0.,len(y)-1.,max(5,round(sec(y)*hz)+1))
  t=ticks/S+at
  p=src(t) if callable(src) else np.broadcast_to(src,(len(t),3))
  p=np.array(p,dtype='d')
  tx,r,pan,forward=pressure(t,p,medium)
  nearest=int(np.argmin(r))
  if tag:self.log.append([tag,round(at,4),round(float(v),2),round(float(tx[nearest]),4),round(float(r[nearest]),3),round(float(pan[nearest]),3),round(float(forward[nearest]),3),round(float(np.max(distancelevel(r,falloff))),2)])
  def mix(delay,d,p,b,dest,amplitude,is_echo=False):
   bal=.912*p if not diffuse else .689*p
   bal=np.clip(bal,-.981,.981)
   loud=db(distancelevel(d,falloff))*amplitude
   loud*=(.931+.067*b)
   # Greater air and pinna loss at short wavelengths on the far side.
   tone=.977*np.exp(-.0103*d)*(.865+.125*b)
   for ch,direction in [(0,-1),(1,1)]:
    e=direction*bal
    response=tone*(1.-np.clip(-e,0,1)*.268)
    side=np.sqrt(np.maximum(0,1-bal*bal))
    near=np.sqrt(1+e)
    g=np.stack((near,near*response,side*direction*(.24 if is_echo else 1.)),1)*loud[:,None]
    span=(delay-(.000279 if medium=='air' else .000066)*e)*S
    insert(dest,ch,streams,ticks,span,g,0)
  mix(tx,r,pan,forward,self.direct,1.)
  if send:
   d=.911+.041*r
   vroom=send*np.clip(d**(-.622),.318,1.)*(1.+.14*np.clip((r-6)/40.,0,1.))
   sp=np.column_stack([np.ones_like(r),np.exp(-r*.009)*.76,.55*np.ones_like(r)])
   for ch,direction in [(0,-1),(1,1)]:
    amp=vroom*np.sqrt(1.+.42*direction*pan)
    g=sp*amp[:,None]*[1.,1.,direction]
    insert(self.send,ch,streams,ticks,tx*S,g,0)
  if reflections and medium=='air':
   # Image sources for the gallery, eaves, glass, northern and southern walls.
   images=[]
   for i,z,mu in [(0,0.,.482),(0,46.785,.265),(1,81.22,.383),(1,2.87,.359),(2,15.46,.386)]:
    delay,d,a,b=pressure(t,reflect(p,i,z),'air')
    images.append([np.mean(d),delay,d,a,b,mu])
   for _,delay,d,a,b,mu in sorted(images,key=lambda t:t[0])[:reflections]:
    amplitude=mu*(.693+.307*smooth(d,0,12))
    mix(delay,d,a,b,self.early,amplitude,True)
 def print(self):
  for x in self.log:print('%-17s %6.3fs %5.1fdB   closest at %6.3fs  %5.2fm  p%+.2f  front%+.2f   %+.2f dB'%tuple(x))
 def commit(self,retain=True):
  print(self.tag,len(self.log),'logged cues')
  for name,x in [('dry',self.direct),('walls',self.early),('send',self.send)]:
   print(' ',name,'RMS %5.1f peak %5.1f'%(level(rms(x)),level(np.max(abs(x)))))
   if retain:save('field/'+self.tag+'-'+name,x)
  if retain:(TRACKS/'field'/(self.tag+'.json')).write_text(json.dumps(self.log,indent=2))
(TRACKS/'field').mkdir(exist_ok=True)
if __name__=='__main__':
 print(eye(20))
 h=Hall('sample')
 h.place(20.,subject('featured',0,1),load(SRC/'splash1_0.wav'),-35.,reflections=3,tag='test')
 h.print()
 h.commit(False)
