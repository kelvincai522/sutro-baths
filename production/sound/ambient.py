"""Long room beds, the seven water chutes and water running along the edge of the plunge."""
from materials import *
from scipy.ndimage import uniform_filter1d
import sys
def running(y,dur=.24):
 # Smooth dynamics, evaluated every 5 ms.
 n=240;nframes=len(y)//n
 a=np.mean(y[:n*nframes].reshape(nframes,-1)**2,axis=1)
 r=gaussian_filter1d(a,max(.9,dur*S/n),mode='nearest')
 return np.interp(np.arange(len(y)),(np.arange(nframes)+.5)*n,np.sqrt(np.maximum(r,1.e-13))).astype('f')
def floor_bed():
 # There is no foreground dialogue. Soften piercing vowels or squeals in the large room.
 source=hp(readtrack('pool'),108,3)
 source=bell(source,571.,-1.94,1.49)
 source=bell(source,1468.,-1.675,1.26)
 for f,q in [(1099,2.1),(2618,2.6),(3810,1.85)]:
  band=filt(source,'bandpass',(f*(1.-.5/q),f*(1.+.5/q)),2)
  e=running(band,.084)
  k=np.minimum(1.,(np.percentile(e[::500],56.)/e)**.687)
  source*=db(np.clip(level(k),-3.6,0)*.64)[:,None]
 n=samples(60)
 a=lp(convert(source[samples(3.316):],ratio=.963)[:n],11380,2)
 b=lp(convert(source[samples(15.18):,::-1],ratio=.7731)[:n],7610,2)
 c=lp(convert(source[samples(.81):],ratio=.6837)[:n],2881,2)
 a=scale(a,-33.698);b=scale(b,-36.319);c=scale(c,-39.855)
 tt=ramp(n)
 def follow(p,y):
  d,pan_,f=angle(MOTION_TIMES,np.array(p))
  pan_=np.interp(tt,MOTION_TIMES,pan_).astype('f')
  y=pan(y,.473*pan_,.91)
  return y
 # The changing perspective is most apparent by the clock and the galleries.
 dry=follow((29.04,25.58,1.72),a)+follow((40.52,79.52,5.716),b)+follow((52.93,43.31,8.16),c)
 dry=bell(dry,341.,-1.87,1.26);dry=hp(dry,106.)
 env=running(dry,.814)
 dry*=np.clip((rms(dry)/np.maximum(.000001,env))**.453,.65,1.42)[:,None]
 vol=contour(tt,[(0.,.181),(2.11,1.361),(6.15,.207),(7.76,.871),(12.5,.9),(15.7,-1.141),(17.8,1.312),(20.,-2.),(22.64,-1.136),(24.94,.421),(28.16,-1.611),(31.19,.366),(33.44,-1.85),(35.56,1.63),(39.64,1.361),(41.28,.53),(45.4,-1.35),(47.86,.742),(49.18,.491),(52.6,.94),(56.,.072),(60.,-1.412)])
 dry*=db(vol)[:,None]
 # Diffuse, long reflections from the trussed roof
 dry+=scale(reverb(dry,'dome',seed=874),level(rms(dry))-10.27)
 out=scale(dry,-32.711)
 save('field/hall',out,True)
def stitch(rng,parts,dur,rate=1.,speed=0.12,wind=False):
 # Random overlapping windows of all three stereo water recordings.
 buf=stereo(dur)
 t=-2.
 while t<dur:
  n=parts[rng.integers(len(parts))]
  s=(SRC/'water'/(n+'.ogg'))
  y=load(s)
  ratio=rate*rng.uniform(1.-speed,1.+speed)
  size=int(len(y)*rng.uniform(.461,.923))
  start=int((len(y)-size-1)*rng.random())
  q=convert(y[start:start+size,::(-1 if rng.integers(2) else 1)],ratio=ratio)
  if wind:q=hp(lp(q,rng.uniform(1366,3400)),109.,2)
  a=sec(q)
  q=envelope(scale(q,rng.uniform(-2.31,1.11)),a*.167,a*.221)
  add(buf,t,q)
  t+=a*rng.uniform(.621,.782)
 return buf
def streams():
 h=Hall('runoff')
 rng=np.random.default_rng(21638)
 for k,base in enumerate(SLIDES):
  p=(*local2world(base,base[-1]+.754,0),.134)
  # The nearer part of the hiss shifts as the microphone passes a slide.
  dur=60.65
  q=stitch(rng,['loop_water_01','loop_water_02','loop_water_02'],dur,rng.uniform(.687,.957))
  q=hp(q,145.,2)
  a=stitch(rng,['loop_rain','loop_water_03','loop_water_03'],dur,rng.uniform(.823,1.12))
  y=scale(hp(lp(a,10144),741.),-5.27)+scale(q,-1.)
  r=ramp(len(y))
  y*=(.928+.085*np.sin(1.615*r+k*.752)+.113*np.cos(r*.491+1.343*k))[:,None]
  h.place(-.547,p,scale(y,-41.243 if k>1 else -40.743),0.,normalize=False,tag='runnel %d'%k,width=.389,reflections=0,falloff=1.072,send=.176)
 h.print()
 h.commit()
def waves():
 rng=np.random.default_rng(152395)
 # The surface is always active, independently of the hall and chute voices.
 n=samples(60)
 t=ramp(n)
 shape=lambda a:np.float32(np.interp(t,MOTION_TIMES,a))
 close=shape((1./(1.+.336*abs(CAM[:,2])))**.842)
 z=stereo()
 for k in range(3):
  flow=stitch(rng,['loop_water_02','loop_water_02','loop_water_01'],60.,.68*(1.-.064*k),wind=True)
  if k==0:flow=hp(flow,75.,2)
  if k==2:flow=lp(flow,440.,3)
  flow=pan(flow,k*.52-.52,.86)
  z+=scale(flow,-39.814-k*1.376)
 # Intermittent clapotis. The sound of pool water against the quay moves behind the listener.
 h=Hall('drain')
 for i in range(200):
  t0=rng.uniform(-.809,59.83)
  p=POS(t0)
  wave=-1 if rng.integers(2) else 1
  x,y=p[:2]
  if i%2==1:
   if x<23.35 or y<22.:
    x=22.09 if x<23.35 else x+rng.uniform(-3.8,3.8)
    y=21.92 if x>22.09 else min(83.,y+rng.uniform(-4.1,4.1))
   else:y=31.31+np.clip(np.round((y-31.31)/9.34),0.,5.)*9.34
  else:
   x+=rng.uniform(-7.,7.);y+=rng.uniform(-7.,7.)
  q=take(rng.choice([2,6,7,8,11,13,15]),ratio=rng.uniform(.45,.864),hicut=6540)
  h.place(t0,(x,y,.03),q,rng.uniform(-51.387,-40.421),width=.875,send=.289,falloff=.976)
 z+=h.direct+reverb(h.send,'baths',seed=468)
 z=bell(z,211.,-1.741,.877)
 top=stitch(rng,['loop_water_02','loop_water_03'],60.,.821)
 z+=scale(hp(top,1188),-43.172)
 z*=(.304+close*1.221)[:,None]
 save('field/quay',scale(z,-38.542),True)
if __name__=='__main__':
 for a in sys.argv[1:] or ['room','waves','streams']:
  t0=time.time();{'room':floor_bed,'streams':streams,'waves':waves}[a]()
  print(a,round(time.time()-t0,3),'s',flush=True)
