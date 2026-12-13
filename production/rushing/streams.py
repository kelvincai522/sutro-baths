"""Synchronise the wet feet, travelling wave and spout with the
new measurements. Preserve the original score sample for sample.
"""
from crest import *
sys.path.insert(0,str(ROOT/'balcony'))
from printsound import *
from materials import paw,puff,ripple,noise,bubble
from acoustics import Hall
from hashlib import sha256
here=Path(__file__).resolve().parent
rng=np.random.default_rng(2196+PERSON)
def streams(ch,heel):
 h=Hall('The clock and the western stair')
 for side in (0,1):
  data=heel.pads(LOC)[:,side]
  s,y,depth,u,v,external,w,rel,force,clear,wet=data.T
  positions=point(s,y,surface(s,y)+np.maximum(depth*.5,.002))
  curve=CubicSpline((LOC+OFFSET-1.)/24.,positions,axis=0)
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
  h.place((LOC[0]+OFFSET-1.)/24.,curve,z,-39.18,tag='Near heel '+str(side),width=.37,reflections=3,send=.29,falloff=.79)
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
 h.place((first+OFFSET-1.)/24.,plate.project(np.array([plate.length+.711,.017,.026])),envelope(z,.326,.374),-34.23,
          tag='Free fall into the pool',width=.812,reflections=4,send=.326,falloff=.896)
 h.print()
 a=slice(samples(26)+2000*OFFSET,samples(33.5)+2000*OFFSET)
 room=h.send[a]
 tail=reverb(room,'baths',duration=7.5,seed=776+PERSON)
 tail+=.41*reverb(room,'dome',duration=7.5,seed=84+PERSON)
 final=stereo()
 final[a]=hp(h.direct[a]+1.156*h.early[a]+.868*tail,71.,2)
 return final
if __name__=='__main__':
 p=here/'cache'/(sys.argv[1]+str(PERSON))
 ch=Channel(p)
 heel=Bow(ch,'proxy' in sys.argv)
 t=streams(ch,heel)
 np.save(p/'wettrack.npy',t.astype('f'))
 print(TITLE,level(rms(t)),flush=True)
