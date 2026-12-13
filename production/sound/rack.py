"""48 kHz stereo recording and room response. All dynamics processing is floating point."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
from functools import lru_cache
import numpy as np
import soundfile as sf
from scipy import signal as ss
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
from scipy.interpolate import PchipInterpolator
import soxr,pyloudnorm as pyln
import json,time,math
S=48000
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'src'
TRACKS=ROOT/'tracks'
TRACKS.mkdir(exist_ok=True)
def samples(t):
 return round(S*t)
def sec(x):
 return len(x)/S
def stereo(t=60,channels=2):
 return np.zeros((samples(t),channels),'f')
def ramp(n):
 return np.arange(n,dtype=np.float32)/S
def db(v):
 return 10.**(v*.05)
def level(x):
 return 20*np.log10(np.maximum(x,1e-9))
def rms(y):
 return float(np.sqrt((y*y).mean(dtype='d')+1e-22))
def scale(y,db_):
 return np.float32(db(db_)/rms(y))*y
def smooth(x,a=0.,b=1.):
 x=np.clip((x-a)/(b-a),0.,1.)
 return x*x*(3.-2.*x)
def contour(t,marks):
 ts,vs=zip(*marks)
 return np.float32(PchipInterpolator(ts,vs)(np.clip(t,ts[0],ts[-1])))
def envelope(y,in_=0.,out=0.,mag=1):
 y=y*mag
 if in_:
  n=min(len(y),samples(in_));w=np.sin(np.linspace(0.,np.pi*.5,n,dtype='f'))**2
  y[:n]*=w.reshape((-1,)+(1,)*(y.ndim-1))
 if out:
  n=min(len(y),samples(out));w=np.cos(np.linspace(0.,np.pi*.5,n,dtype='f'))**2
  y[-n:]*=w.reshape((-1,)+(1,)*(y.ndim-1))
 return y
def add(out,at,y,gain=1.):
 start=samples(at)
 i=max(0,-start)
 j=min(len(y),len(out)-start)
 if j<=i:return
 out[start+i:start+j]+=y[i:j]*gain
def shift(y,t):
 dst=np.zeros_like(y);add(dst,t,y)
 return dst
def convert(y,s=S,ratio=1.):
 if s==S and ratio==1:return y.copy()
 return np.float32(soxr.resample(np.ascontiguousarray(y),s,S/ratio,quality='HQ'))
@lru_cache(160)
def load(path):
 y,s=sf.read(path,dtype='float32',always_2d=True)
 return convert(y,s)
@lru_cache(120)
def design(kind,f,n):
 return ss.butter(n,f,btype=kind,fs=S,output='sos')
def filt(y,kind,f,order=2):
 return ss.sosfilt(design(kind,f,order),y,axis=0).astype('f')
def hp(y,f,n=2):
 return filt(y,'highpass',f,n)
def lp(y,f,n=2):
 return filt(y,'lowpass',f,n)
def bell(y,f0,gain=0.,q=1.):
 if gain==0:return y
 w0=2*np.pi*f0/S
 A=db(gain*.5)
 a=np.sin(w0)/(2*q);d=-2*np.cos(w0)
 return ss.lfilter((1+a*A,d,1-a*A),(1+a/A,d,1-a/A),y,axis=0).astype('f')
def pan(y,p=0.,width=.72,delay=.0):
 # Stereo M/S with equal-power panning. Optionally delay the distant ear.
 p=np.clip(p,-.999,.999)
 if y.ndim==1:
  m=y;d=0.
 elif y.shape[1]==1:
  m=y[:,0];d=0.
 else:m=(y[:,0]+y[:,1])*.5;d=(y[:,0]-y[:,1])*.5*width
 side=np.sqrt(1.-p*p)*d
 z=np.empty((len(m),2),'f')
 z[:,0]=m*np.sqrt(1.-p)+side;z[:,1]=m*np.sqrt(1.+p)-side
 if delay:
  j=round(abs(p)*delay*S);c=0 if p>0 else 1
  if j>0:z[j:,c]=z[:-j,c];z[:j,c]=0.
 return z
def peak_rms(y,dt=.0625):
 n=round(dt*S)
 if len(y)<2*n:return rms(y)
 return float(np.sqrt(np.max(np.mean((y[:len(y)//n*n]**2).reshape(len(y)//n,-1),1))))
def readtrack(name):
 return sf.read(TRACKS/(name+'.wav'),dtype='float32',always_2d=True)[0]
def save(name,y,stats=False):
 z=np.float32(y);assert np.isfinite(z).all()
 sf.write(TRACKS/(name+'.wav'),z,S,subtype='FLOAT')
 if stats:info(name,z)
def info(name,y,full=False):
 l,r=y.T
 corr=np.mean(l*r)/(rms(l)*rms(r))
 pk=level(np.max(abs(y)))
 try:integr=pyln.Meter(S).integrated_loudness(y)
 except Exception:integr=level(rms(y))
 print('%22s %.2fs  RMS%6.2f  peak%6.2f  I%6.1f  cor%.3f'%(name,sec(y),level(rms(y)),pk,integr,corr),flush=True)
 if full:
  for dt in [1.,3.]:
   n=samples(dt)
   rmses=[round(float(level(rms(y[j:j+n]))),1) for j in range(0,len(y),n)]
   print(dt,rmses)
def space(style='stage',seed=123):
 # Simulate early reflections and a dense, independently decaying tail in six frequency ranges.
 # The pool hall has stone and tile on its lower perimeter and glass/iron above it.
 settings={
  'stage':(.019,.072,[-1,0,0,-.6,-2.36,-5.27],[2.93,2.65,2.43,2.23,1.77,1.13],.45),
  'baths':(.013,.123,[-3,-1.42,-.28,0,-1.41,-4.15],[3.96,4.477,4.153,3.5,2.81,1.493],.61),
  'dome':(.041,.181,[.34,.26,-.4,-1.7,-3.88,-5.786],[5.45,5.28,4.225,3.645,2.963,1.85],.295),
  'below':(.006,.038,[1.1,1.4,-1.1,-4.1,-7.6,-11.2],[1.4,1.38,1.21,.926,.651,.52],.214)}
 pre,spread,tones,times,early=settings[style]
 n=samples(max(times)+pre+.1)
 rng=np.random.default_rng(seed)
 def kernel():
  # Summed sparse image-source reflections, blended into filtered noise.
  t=ramp(n);z=np.zeros(n,'f')
  delays=pre+rng.uniform(.0,spread,17)
  for d in delays:
   z[samples(d)]+=rng.choice([-1,1])*rng.uniform(.51,1.)*np.exp(-(d-pre)/spread)
  z=lp(z,11500,2);z*=early/max(.001,np.linalg.norm(z))
  env=smooth(t,pre*.8,pre+spread*.8)
  edge=[46,142,449,1280,3210,7190,15760]
  tail=np.zeros(n,'f')
  for lo,hi,v,rt in zip(edge,edge[1:],tones,times):
   b=filt(rng.standard_normal(n,dtype='f'),'bandpass',(lo,hi),2)
   tail+=b*db(v)*np.exp(-6.908*(t-pre)/rt)*env
  tail/=np.linalg.norm(tail)
  z+=tail
  return z
 q=np.array([kernel() for i in range(4)],np.float32)
 q=q.reshape(2,2,n)
 q[0,1]*=.66;q[1,0]*=.66
 for i in [0,1]:q[i]/=np.linalg.norm(q[i])
 return q
@lru_cache(None)
def response(style,seed):return space(style,seed)
def reverb(y,style='stage',duration=None,seed=2358):
 ir=response(style,seed)
 n=y.shape[0] if duration is None else samples(duration)
 z=np.zeros((n,2),'f')
 for i in range(2):
  for j in range(2):
   s=ss.oaconvolve(y[:,j],ir[i,j])
   z[:len(s),i]+=s[:n]
 return z
if __name__=='__main__':
 for a in ['stage','baths','below','dome']:
  v=space(a);print(a,v.shape,np.round(v.max(axis=2),3))
