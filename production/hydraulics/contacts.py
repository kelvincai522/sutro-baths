"""Synchronise the two skimming heels, free spout and metal rung with the
new measurements. Preserve the original score sample for sample.
"""
from crest import *
sys.path.insert(0,str(ROOT/'balcony'))
from printsound import *
from materials import paw,puff,ripple,noise,bubble
from acoustics import Hall
from hashlib import sha256
here=Path(__file__).resolve().parent
mix=here.parent/'balcony'/'tracks'/'locked'
rng=np.random.default_rng(47987)
def tone(dur,release=False):
 # Wet palm, followed by short, damped rung and wall vibrations. Each
 # mode decays faster as the hand closes around the rung.
 t=ramp(samples(dur))
 u=1. if not release else .43
 z=noise(rng,dur,221.,1861.)*puff(t,.011,.0067,.013,.714)
 z+=noise(rng,dur,130.,609.)*puff(t,.009,.0051,.027,.832)
 z+=noise(rng,dur,1144.,4381.)*puff(t,.012,.007,.025,.185)
 for a,b,c,d in [(263.,.032,.393,.251),(783.,.061,.42,.837),(1275.,.066,.16,.11),(2682.,.041,.067,.741)]:
  q=np.maximum(0.,t-.0063)
  rise=(1.-np.exp(-q/.00132))
  z+=c*u*rise*np.sin(TAU*(a*q+d))*np.exp(-q/b)*np.exp(-np.maximum(0,q-.028)/.046)
 return envelope(z,.003,.031)
def streams(ch,heel):
 h=Hall('Along the north wall')
 for side in (0,1):
  data=heel.pads(LOC)[:,side]
  s,y,depth,u,v,external,w,rel,force,clear,wet=data.T
  positions=point(s,y,surface(s,y)+np.maximum(depth*.5,.002))
  curve=CubicSpline((LOC-1)/24.,positions,axis=0)
  tq=(LOC[-1]-LOC[0])/24.
  t=ramp(samples(tq))
  times=LOC[0]+t*24.
  # Higher frequencies are exposed mainly when the foot brushes a fast
  # train of capillary ripples. The wetness field attenuates a raised heel.
  attack=np.clip(np.gradient(wet,.25)*.73+.061,.0,.451)*wet
  high=np.interp(times,LOC,np.sqrt(force)*(.39+.66*np.tanh(abs(rel)*.417))+.41*attack)
  low=np.interp(times,LOC,wet*np.sqrt(depth.clip(.000001)/.011)*(.16+.81*force)+attack)
  z=(noise(rng,tq,182.,1111.)*low*.42+noise(rng,tq,515.,3717.)*high*.41+
    noise(rng,tq,2751.,13250.)*high*.272)
  z=ripple(rng,z,slow=.36,hi=144.)
  z=envelope(z,.075,.103)
  h.place((LOC[0]-1)/24.,curve,z,-39.18,tag='Near heel '+str(side),width=.37,reflections=3,send=.29,falloff=.79)
 # At the pool the sudden pulse of water falls before the main entry.
 # Convolve the packet arrivals with the response of a shallow splash.
 first=698;last=739
 packet=np.arange(first,last+.001,.125)
 dep,ux,vy=ch.discharge(packet[:,None],ch.y[None,:])
 flight=np.sqrt(2.*(.148+dep+.011*abs(ch.y[None,:])/(.478*plate.span))/9.81)
 energy=dep*ux*ch.dy*(.43*ux**2+4.905*dep)
 arrival=(packet[:,None]-first)/24.+flight
 where=np.rint(arrival*S).astype(int)
 hist=np.zeros(samples(2.4))
 np.add.at(hist,where,energy)
 n=len(hist)
 smooth0=blur(hist,sigma=91.)
 drive=np.sqrt(smooth0/.002)
 drive=(drive-np.median(drive[24001:40000])*.9).clip(.0,16.)
 drive=lp(drive,72.,2).clip(.0,None)
 z=drive*(noise(rng,n/S,351.,2774.)*.37+noise(rng,n/S,1062.,10381.)*.33)
 z=ripple(rng,z,slow=.261,hi=167.)
 h.place((first-1)/24.,(11.749,73.881,.026),envelope(z,.326,.374),-34.23,
          tag='Free fall into the pool',width=.812,reflections=4,send=.326,falloff=.896)
 # Rung 1 as the bather reaches for it, wraps his fingers, then lets go.
 p=(18.717,81.204,.282)
 h.place(28.491,p,tone(.311),-34.752,tag='Damped grip at rung 1',reflections=4,send=.582,falloff=.69,dt=.029)
 h.place(28.429,(18.701,81.099,.069),paw(rng,exit=True),-40.3,tag='Lifting hand',reflections=3,send=.337)
 h.place(30.489,p,tone(.243,True),-44.82,tag='Uncurling',reflections=3,send=.324,dt=.029)
 h.print()
 a=slice(samples(26),samples(33.5))
 room=h.send[a]
 tail=reverb(room,'baths',duration=7.5,seed=776)
 tail+=.41*reverb(room,'dome',duration=7.5,seed=84)
 final=stereo()
 final[a]=hp(h.direct[a]+1.156*h.early[a]+.868*tail,71.,2)
 return final
def take(p):
 y,rate=sf.read(p,dtype='int32',always_2d=True)
 assert y.shape==(60*S,2) and rate==S
 return y>>8
def commit(out,x,gain):
 out.mkdir(exist_ok=True)
 t=np.arange(60*S)/2000.+1.
 wt=(ease(t,655.,666.)*ease(t,778.,743.))[:,None]
 x=(wt*x*db(gain)).astype('f')
 k=np.rint(2**23*x).astype('i')
 result=[]
 for i,(name,title,kind) in enumerate([('Sutro-Baths-stereo','Sutro Baths','Stereo master'),
    ('An-afternoon-at-Sutro-Baths','An afternoon at Sutro Baths','Original score'),
    ('Water-and-gallery','Water and gallery','Effects and ambience')]):
  base=mix/(name+'.wav')
  src=take(base)
  z=src+k if i!=1 else src
  assert abs(z).max()<2**23-1
  assert np.array_equal(z[t<=655],src[t<=655]) and np.array_equal(z[t>=778],src[t>=778])
  dst=out/base.name
  if i!=1:
   sf.write(dst,(z<<8),S,subtype='PCM_24')
   mark(dst,title,kind)
  else:dst.write_bytes(base.read_bytes())
  assert np.array_equal(take(dst),z)
  result.append(z)
  audio=z.astype('f')*(2.**-23)
  info(title,audio)
  print('Peak',level(peak_levels(audio).max(axis=0)),sha256(dst.read_bytes()).hexdigest(),flush=True)
  if i==0:
   assert abs(pyln.Meter(S).integrated_loudness(audio)+16.71)<.158 and peak_levels(audio).max()<db(-1.9)
   area=(t>668)&(t<744)
   info('Shot',audio[area])
   info('Additions',x[area])
   assert abs(np.diff(audio,axis=0)).max()<.45
  if i==2:
   for u,v in [(684.,689.),(696.,709.),(712.,720.),(725.,732.)]:
    mask=(t>u)&(t<v)
    print('Local RMS',u,'to',v,np.round([level(rms(x[mask])),level(rms(audio[mask]))],2))
 assert np.array_equal(result[0],result[1]+result[2])
 print('All samples outside the north run match the original. Stems add up exactly.')
if __name__=='__main__':
 p=here/'cache'/sys.argv[1]
 ch=Channel(p);heel=Bow(ch)
 t=streams(ch,heel)
 commit(p/'sound',t,float(sys.argv[2]) if len(sys.argv)>2 else -1.8)
