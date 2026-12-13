"""Visible surf. A twelve-second exterior perspective in stereo.
The pressure envelope of each sector is drawn from the rendered spray.
Distances and the velocity of sound are in m and seconds.
"""
from rack import *
import sys
sys.path.insert(0,str(ROOT.parent/'windows'))
from flights import xyz
from projected import camvec
src=ROOT/'surf';out=src/'prints';out.mkdir(exist_ok=True)
draw=np.load(src/'spindrift.npz')
times=draw['time']
fields=draw['data']
C=341.5
DURATION=12
ns=samples(DURATION)
T=ramp(ns)
rng=np.random.default_rng(555013)
def blank():return stereo(DURATION)
def trace(a,y,t=T):
 return np.asarray(np.interp(t,a,y),'f')
def coloured(n,exponent=1.15,lo=32.,hi=14222.,channels=2):
 # Random diffuse air at the edges of the field. Roll off DC and LF rumble.
 f=np.fft.rfftfreq(n,1./S)
 w0=rng.standard_normal((n,channels),dtype='f')
 wf=((np.square(f)+lo*lo)**(-.25*exponent)/np.sqrt(1.+(f/hi)**4))[:,None]
 z=np.fft.irfft(np.fft.rfft(w0,axis=0)*wf,n=n,axis=0)
 return scale(hp(z,lo),-12.)
def image(y,width=.95,cor=.41):
 l,r=y.T
 # Share a diffuse centre, retain directional high frequencies.
 q=y+np.roll(y,1,axis=1)*cor
 return pan(q,width=width)
def space(z):
 # The strongest discrete reflections come from the glass drum and the
 # rubble wall. The return from the glass is always to the camera's right.
 mono=z.mean(1)
 bed=blank()
 taps=[(.066,.621,-20.7),(.102,.487,-23.8),(.137,.794,-22.1),(.259,-.327,-27.2),(.493,-.379,-28.3),(.563,.082,-29.3)]
 for i,(dt,p,vol) in enumerate(taps):
  x=lp(hp(mono,145),5521-515*i)
  add(bed,dt,pan(x,p),db(vol))
 t=ramp(samples(1.28))
 blur=lp(hp(rng.normal(size=(len(t),2)),190.),4281.)
 blur*=((t>.128)*np.exp(-7.61*t))[:,None]
 blur*=db(-25.)/np.sqrt(np.sum(blur*blur,axis=0))
 bed+=ss.oaconvolve(z,blur,axes=0)[:ns]
 return np.float32(bed)
def impulse(j):
 # Smooth over the width of the breaker and the delay to the ear.
 q=fields[:,j]
 a=q[:,0]
 m=np.maximum(gaussian_filter1d(a,3.08),1e-9)
 d,p,v=[gaussian_filter1d(q[:,k]*a,3.08)/m for k in [1,2,3]]
 tau=np.maximum.accumulate(times+d/C)
 attack=.133+.0025*np.mean(d)
 release=.449+.011*np.mean(d)
 k=np.arange(-58,80)/24.
 env=np.exp(-np.square(np.minimum(k-.066,0.)/attack)-np.maximum(0.,k-.066)/release)
 force=np.convolve(m,env,mode='full')[58:58+len(m)]/env.sum()
 direction=.702*p
 return trace(tau,force),trace(tau,direction),trace(tau,d),trace(tau,v)
channels=[impulse(i) for i in range(6)]
def waves():
 # One coherent surf bed per group of breakers, shaded by the area of
 # white water, distance and breadth of the sector.
 coast=blank();air=blank();shore=blank()
 ocean=hp(load(src/'ocean.mp3')[:,0],32,3)
 # The continuous wash includes the originally recorded backwash.
 for begin,factor,position,level_ in [(-3.64,.763,.194,-30.8),(-2.147,.896,-.413,-25.6),(1.766,.90,.45,-31.9),(4.96,1.018,-.573,-27.5),(8.939,.792,.379,-28.2),(9.64,.847,-.152,-28.7)]:
  bed=convert(ocean,ratio=factor)
  bed=lp(bell(bed,153.,-2.9,.86),7553.)
  add(coast,begin,pan(scale(envelope(bed,.557,.646),level_),position,delay=.00041))
 # Broad, softly gusting salt wind as the path comes free of the rocks.
 swell=contour(T,[(0.,.76),(1.33,.82),(3.8,.711),(5.8,.95),(7.04,1.137),(10.2,.897),(12.,1.174)])
 wind=image(coloured(ns,1.373,29.,1342.),.982,.293)
 air+=scale(wind,-32.7)*swell[:,None]
 air+=scale(image(coloured(ns,1.31,369.,5957.),1.,.064),-37.9)*swell[:,None]
 coast+=scale(image(coloured(ns,.86,64.,10803.),1.,.156),-32.5)
 # Six independent spatial beds, primed by the numerical sea state.
 for i,(force,p,d,front) in enumerate(channels):
  wash=coloured(ns,1.137,51.,5526.)
  low=coloured(ns,.791,30.,142.)
  crust=coloured(ns,.529,841.,12967.)
  y=scale(image(wash,1.,.235),-33.9)
  y+=scale(image(low,.864,.368),-34.7)
  cutoff=np.clip(.335+.29*front+.347*(65.-d)/65.,.178,.955)
  y+=scale(crust,-33.6)*cutoff[:,None]
  phase=gaussian_filter1d(force[::600],8.16)
  rise=trace(T[::600],phase)
  strength=(force/148.+.012)**.387
  v=np.maximum((force-rise)/np.maximum(85.,rise),0.)
  strength*=np.clip(1.+.94*v,.37,2.)
  shore+=pan(y,p)*strength[:,None]*[.897,1.12,.966,1.263,1.059,.911][i]
 # Local shingle and sharp impacts. The recorded crest of each fragment
 # arrives after the peak emission time by the inverse-range weighted delay.
 marks=[(5,-.17,1,.819,-30.2),(3,-.46,4,.979,-29.8),(1,3.62,1,.867,-25.9),
        (3,4.08,3,.948,-30.4),(2,6.08,4,.781,-27.2),(4,7.04,2,1.039,-29.6),
        (0,7.08,1,.721,-26.35),(5,9.29,2,.849,-30.3),(0,9.58,3,.709,-28.6),
        (2,9.67,2,.949,-28.1),(3,10.17,4,1.093,-27.48)]
 for j,t,idx,pitch,vol in marks:
  z=convert(load(src/('shingle%d.flac'%idx)),ratio=pitch)
  offset=[0,1.78,1.13,.55,.564][idx]/pitch
  n=int(np.argmin(abs(times-t)))
  d,pan_,front=fields[n,j,1:4]
  z=lp(hp(z,48.),np.clip(15984./(1.+d*.0231),3381.,11035.))
  z=envelope(z,.101,.216)
  t0=t+d/C-offset
  # Far-off impacts are broad. The streak beneath the camera is close.
  p=channels[j][1]
  panfield=.662*pan_*.68+.338*np.interp(t0+ramp(len(z)),T,p)
  add(shore,t0,pan(scale(z,vol),panfield,.663))
 return np.float32(coast+air),np.float32(shore)
def bird(i,at,lo,hi,ratio,vol):
 y=load(src/'wing.mp3')[samples(lo):samples(hi),0]
 y=lp(hp(y,713.,4),6526.,2)
 y=scale(envelope(convert(y,ratio=ratio),.054,.066),vol)
 tf=np.linspace(-2.,14.,385)
 cam=np.array([camvec(1.+24.*s) for s in tf])
 delta=xyz(i,tf)-cam[:,:3]
 yaw=np.deg2rad(cam[:,3])
 d=np.maximum(np.linalg.norm(delta,axis=1),4.)
 p=(delta[:,0]*np.cos(yaw)-delta[:,1]*np.sin(yaw))/d
 # Solve for emission time at each ear. A continuous interpolation
 # includes the Doppler shift at the pass without changing the call.
 z=blank()
 for ear,a in enumerate([-1.,1.]):
  tau=tf+d/C-a*.00028*p
  emit=np.interp(T,tau,tf)
  sound=np.interp(emit-at,ramp(len(y)),y,left=0.,right=0.)
  amp=(39./(trace(tf,d,emit)+11.))**1.12
  gain=np.sqrt(1.+.835*a*trace(tf,p,emit))
  z[:,ear]=sound*gain*amp
 return z
def flight():
 # Short bursts taken from different spans of the recording.
 return bird(0,2.531,.075,1.568,1.014,-35.1)+bird(1,5.192,3.077,4.575,.946,-39.4)+bird(3,9.049,1.578,2.759,.916,-36.8)
def fit(tracks):
 meter=pyln.Meter(S)
 mix=sum(tracks.values())
 mag=db(-18.17-meter.integrated_loudness(mix))
 mx=np.amax(abs(soxr.resample(mix,S,S*4)))
 mag=min(mag,db(-2.)/mx)
 for name in tracks:
  tracks[name]*=np.float32(mag)
  tracks[name][[0,-1]]=0.
 mix=sum(tracks.values())
 for name,y in list(tracks.items())+[('The western shore',mix)]:
  info(name,y,name=='The western shore')
  sf.write(out/(name+'.wav'),y,S,subtype='PCM_24')
 peak=level(np.max(abs(soxr.resample(mix,S,S*4))))
 print('dBTP %.3f'%peak)
 assert peak< -1.99 and (mix[0]==0.).all() and (mix[-1]==0.).all()
 assert np.max(np.abs(sum(sf.read(out/(k+'.wav'))[0] for k in tracks)-mix))<1e-6
if __name__=='__main__':
 a,b=waves()
 c=bell(flight(),2491.,1.68,1.14)*db(4.13)
 fit({n:envelope(hp(y+space(y),26.,2),.117,.613) for n,y in [('Across the strait',a),('Breakers',b),('Western gulls',c)]})
