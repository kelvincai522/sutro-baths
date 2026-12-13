"""Fresh foley for the building and the water. The random seed follows the bather,
so the same stroke never reuses the same sound. Dimensions in metres and seconds.
"""
from acoustics import *
TAU=2*np.pi
POOL={
 1:('splash_01',.058,.861),2:('splash_02',.020,.569),3:('splash_03',.027,.539),
 4:('splash_04',.013,.71),5:('splash_05',.021,.834),6:('splash_06',.012,.368),
 7:('splash_07',.022,1.15),8:('splash_08',.026,.533),9:('splash_09',.006,.226),
 10:('splash_10',.022,.194),11:('splash_11',.013,.977),12:('splash_12',.047,.619),
 13:('splash_13',.021,.589),14:('splash_14',.009,.417),15:('splash_15',.018,.366),
 16:('splash1_0',.552,1.44),17:('splash2_0',.665,1.641),
 18:('cannon_miss_0',0.,1.59),19:('splash',.219,1.563)}
def take(n,ratio=1.,clip=None,mono=False,hicut=16900):
 name,a,b=POOL[n]
 path=SRC/'water'/(name+'.ogg') if n<=15 else SRC/(name+'.wav') if n<18 else SRC/'foley'/(name+('.ogg' if n==18 else '.wav'))
 y=load(path)
 y=y[samples(a):samples(b)]
 if clip:y=y[:samples(clip)]
 fade=min(.121,sec(y)*.22)
 y=hp(envelope(y,.0025,fade),63,2)
 y=lp(y,hicut,2)
 if mono:y=y.mean(1)
 elif y.shape[1]==1:y=pan(y)
 return convert(y,ratio=ratio)
def noise(rng,dur,lo,hi,order=2):
 z=rng.standard_normal(samples(dur),dtype='f')
 a=hp(lp(z,hi,order),lo,order)
 return a/np.float32(rms(a))
def puff(t,peak,width,tail,amp=1.):
 return amp*np.exp(np.where(t<peak,-((t-peak)/width)**2,-(t-peak)/tail))
def ripple(rng,y,loud=1,slow=.32,hi=83):
 a=rng.standard_normal(len(y),dtype='f');env=lp(hp(a,2.3,1),hi,2)
 env=env/np.float32(np.std(env))
 return y*np.maximum(.014,loud*(1.+slow*env))
def bubble(rng,radius,b=1.,strength=1.):
 # Resonant tone of an air pocket. Frequency rises slightly during collapse.
 freq=min(16000.,3.265/radius)
 dur=(.0097+.03279*(975./freq)**.569)*b*rng.uniform(.617,1.341)
 t=ramp(samples(dur));q=t/dur
 phi=TAU*freq*t*(1.+rng.uniform(.018,.124)*q+rng.uniform(-.042,.21)*q*q)
 y=(np.sin(phi)+rng.uniform(.05,.27)*np.sin(phi*1.993)) if freq<6910. else np.sin(phi)
 y*=np.exp(-q*7.2)*smooth(q,0.,.026)
 return y*strength
def cloud(rng,duration,n,scale_r,loc=.21,skew=.7,under=False):
 out=stereo(duration)
 size=len(out)
 for i in range(n):
  delta=rng.gamma(1.9,.55)**skew*loc
  if delta>duration:continue
  radius=np.clip(np.exp(rng.normal(np.log(scale_r),.725)),.000235,.0198)
  amp=np.sqrt(radius/scale_r)*10**(rng.uniform(-13.,-1.)*.05)
  y=bubble(rng,radius,b=1.28 if under else .752,strength=amp)
  add(out,delta,pan(y,rng.uniform(-.861,.864)))
 return hp(envelope(out,.002,.16),88,2)
def fall(rng,kind='dive',h=1.):
 # The air pocket closes under a diver. Broader landings displace water sooner.
 j=kind=='jump';s=kind=='rider';r=kind=='rings'
 major=kind=='high';delay=(.133 if j else .185 if r else .073 if s else .086 if major else .105)
 spread=1.27 if s or j else .947 if r else 1.
 duration=2.067
 t=ramp(samples(duration));out=stereo(duration)
 u=rng.uniform
 def layer(start,q,gain,pp=0.,width=.576):
  z=pan(q,pp,width)
  add(out,start,at_peak(z,gain,.087))
 # Surface tap, shoulder entry, lower pressure wave from the closing cavity.
 layer(.0,take(rng.choice([5,12,13,14,15]),u(.59,.89),hicut=12500),-13.3 if s or r else -9.2)
 a=noise(rng,duration,169.,1491.,2)*puff(t,.015,.011,.082)
 a+=.27*noise(rng,duration,1298,8100)*puff(t,.022,.015,.136)
 layer(.007,a,-6.55 if j or s else -5.54,u(-.11,.14))
 for i in range(3 if not r else 2):
  v=delay+u(-.025,.041)+.044*i
  z=ripple(rng,noise(rng,duration,145.,u(635,1414)),slow=.437,hi=u(32,114))*puff(t,v,u(.039,.078),u(.093,.19))
  layer(0.,z,(-3.98 if not r else -5.89)-1.841*i,u(-.439,.44))
 a=noise(rng,duration,42.,152.,3)*puff(t,delay+.041,.072,.161)
 a+=noise(rng,duration,51.,213.,3)*puff(t,delay+.238,.032,.159,.467)
 layer(.01,a,-4.234 if major else -7.34 if r else -5.881)
 # Actual impact recordings, independently time-stretched using playback rate.
 actual=18 if kind in ['jump','dive','high'] else 19
 if actual==18:
  source=take(18,u(.79,1.139)*(1.086 if r else 1),hicut=9200)
  # Different lengths on the front and rear breaks in the plume.
  source*=np.exp(-ramp(len(source))[:,None]*.86)
  layer(delay-.025,source,u(-5.418,-3.175),u(-.16,.14))
 else:layer(.0,take(19,u(.888,1.363),hicut=8460),u(-5.38,-3.413),u(-.162,.116))
 layer(delay*.82,take(rng.choice([16,17]),u(.523,.782),hicut=10150),-7.964,u(-.292,.294))
 layer(delay+u(.121,.233),take(11,u(.63,1.01),hicut=11220),-10.634,u(-.174,.217))
 # Fine spray and the returning curtain. the latter is broader than the core.
 for k in range(4):
  v=delay+u(.052,.162)
  q=ripple(rng,noise(rng,duration,u(310,840),u(5310,10620)),slow=.278,hi=132)
  g=puff(t,v,.084*spread,.114*spread)+puff(t,v+.452,u(.111,.241),u(.141,.282),u(.31,.74))
  layer(0.,q*g,(-10.2 if s else -12.88)+u(-2,1),(-1)**k*u(.312,.741))
 layer(delay+.102,cloud(rng,1.961,541 if s else 394,.00339,.385,.896),-11.241 if j or s else -13.242)
 for k in range(7 if s else 5):
  v=delay+u(.14,.782)
  layer(v,take(rng.choice([2,6,8,12,13,14,15]),u(.67,1.61),hicut=13960),u(-22.88,-15.72),u(-.781,.781))
 # The stereo spread remains subtle except during the high dive beside the camera.
 return envelope(hp(out,45.,2),.003,.39)
def board(rng,anchor=1):
 # A mellow wooden knock, an elastic flex and a bright response at the iron collar.
 u=rng.uniform
 t=ramp(samples(.962));x=np.zeros_like(t)
 base=87.44*u(.8,1.17)*anchor
 f0=np.array([base,base*2.347,base*3.434,base*4.97,base*6.39,base*13.2])
 for f,vol,rate in zip(f0,[.63,.87,.42,.246,.18,.104],[15.3,21.4,28.61,35.38,23.35,27.44]):
  x+=vol*np.sin(TAU*f*t+rng.uniform(0.,TAU))*np.exp(-rate*t)
 x+=noise(rng,sec(t),80,1246,2)*np.exp(-44.2*t)*.66
 x+=noise(rng,sec(t),1100,3573,2)*np.exp(-154*t)*.431
 x*=smooth(t,0,.0044)
 # Rustling spring movement, modulated as the end comes to rest.
 z=noise(rng,sec(t),81,443,2)*np.exp(-5.81*t)
 x+=z*.216*(.561-.434*np.cos(t*27.))
 for k in range(3):
  s=np.maximum(t-.137-k*.226,0.)
  x+=np.sin(TAU*(645.+154*s)*anchor*s)*ripple(rng,np.exp(-30*s),slow=.442,hi=193)*smooth(s,0,.0106)*(.082-0.024*k)
 return envelope(x,.0016,.19)
def creak(rng,wood=True):
 u=rng.uniform
 n=samples(u(.217,.488));t=ramp(n)
 z=noise(rng,sec(t),621.,3131.)*.218
 f0=u(250,467) if wood else u(494,926)
 q=t/t[-1];amp=np.sin(q*np.pi).clip(0,1)**1.56
 f=f0*(1.+u(-.34,.321)*q+.065*noise(rng,sec(t),2,51))
 for i in [1,2,4,7]:
  z+=np.sin(TAU*rf(f*i)+u(.0,2*np.pi))/i
 return envelope(ripple(rng,z*amp,slow=.82,hi=122),.023,.05)
def rf(f):return np.float32(np.cumsum(f,dtype=np.float64)*(1./S))
def slide(rng,duration):
 # A thin fan of water and wet wool drawn quickly over sheet brass.
 t=ramp(samples(duration));q=t/duration
 z=noise(rng,duration,218,1118)*(.29+smooth(q,0,.673)*.421)
 z+=noise(rng,duration,491,4632)*(.129+.415*q)
 z+=noise(rng,duration,2120,14944)*(.064+.256*q*q)
 z=ripple(rng,z,slow=.152,hi=39)
 w=rf(388+338*q+noise(rng,duration,1.,65)*17)
 z+=.119*np.sin(w*TAU)+.051*np.sin(w*TAU*2.55)
 out=pan(z)
 for i in range(7):
  delay=rng.uniform(.17,.9)
  add(out,duration*delay,at_peak(take(rng.choice([6,8,15,13]),rng.uniform(.82,1.32)),rng.uniform(-17.4,-10.41)))
 return out*(smooth(q,.011,.883)*smooth(q,1.,.86)*(.6+.52*q))[:,None]
def paw(rng,speed=1.,exit=False,toe=False):
 dur=rng.uniform(.226,.541) if not exit else rng.uniform(.456,.654)
 t=ramp(samples(dur));choice=[2,5,6,7,8,14,15] if exit else [2,3,5,8,12,13,14,15,16,17]
 variation=rng.uniform(.715,1.18)
 z=noise(rng,dur,157.,871.)*puff(t,.021,.017,.078)
 z+=noise(rng,dur,620.,3846.)*puff(t,.04,.022,.057,.774)
 z+=noise(rng,dur,1413.,12730.)*puff(t,.076,.032,.191,.351)
 z=ripple(rng,z,slow=.391,hi=77)
 q=take(rng.choice(choice),variation*(1.317 if toe else .79),hicut=13040.,mono=True)
 q=at_peak(q,-1.372 if not exit else -3.623,.081)
 if exit:z*=.42
 add(z,.018 if exit else .003,q)
 if exit:
  for l in range(4):
   y=bubble(rng,rng.uniform(.0013,.0044),b=.617)
   add(z,rng.uniform(.026,.269),y,.32)
 return envelope(z,.009 if exit else .002,.124)
def step(rng,bare=True):
 t=ramp(samples(.261))
 a=noise(rng,.261,62,425)*puff(t,.021,.022,.042)
 a+=noise(rng,.261,290,1906)*puff(t,.013,.005,.019,.773)
 a+=noise(rng,.261,181,2630)*puff(t,.083,.034,.033,.323)
 a+=noise(rng,.261,848,6215)*puff(t,.168,.031,.026,.172)
 if not bare:
  raw=load(SRC/'foley'/'steps-wood.wav')[:,0]
  n=samples(rng.choice([.216,.946,1.653,2.37]))
  b=convert(raw[n:n+len(t)],ratio=rng.uniform(.864,1.176))
  add(a,.002,at_peak(hp(b,47),-.294))
 else:
  add(a,.012,at_peak(take(rng.choice([14,15,6,2]),rng.uniform(.729,1.081),mono=True),-12.338))
 return envelope(a,.004,.041)
def clap(rng):
 # A pair of cupped hands, with a short, irregular exciter for the fingers.
 t=ramp(samples(.123))
 f=rng.uniform(548,1295)
 wave=noise(rng,sec(t),351,2696)*puff(t,.004,.003,.009)
 wave+=.33*noise(rng,sec(t),2101,9656)*puff(t,.003,.002,.0136)
 for i in range(5):
  q=t-rng.uniform(.001,.0094)
  wave+=.412*np.sin(TAU*f*(1.+rng.uniform(-.17,.174))*q)*puff(q,.0024,.0013,rng.uniform(.004,.013))
 return envelope(hp(wave,161.,2),.0015,.042)
if __name__=='__main__':
 rng=np.random.default_rng(2453)
 for kind in ('dive','rider','jump','rings','high'):
  f=at_peak(fall(rng,kind),-22.5)
  info(kind,f)
