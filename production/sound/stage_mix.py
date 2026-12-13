from rack import *
# Desired left/right energy difference of the instrument sections, dB.
balance={'bass':-1.5,'bassoon':-.64,'bell':-3.1,'cello':-3.1,'clar':1.42,'cp':-3.87,
   'flute':-.414,'plain':-.627,'harp':3.42,'horn':1.264,'oboe':-1.91,'trem':-3.52,
   'viola':-.81,'vln':2.93,'vt':2.73,'vp':3.411,'hand':2.03,'drum':.047}
def centre(y,goal):
 q=level(rms(y[:,0])/rms(y[:,1]))
 gain=db(np.array([.5,-.5],'f')*(goal-q))
 new=y*gain
 return np.float32(new*(rms(y)/rms(new)))
def orchestra(name='orchestra',levels=None,probe=True):
 parts=TRACKS/'score'
 def take(k):
  return sf.read(parts/(k+'.wav'),dtype='float32',always_2d=True)[0]
 dry=stereo(66);bus=take('room-send');control=levels or {}
 for p in sorted(parts.glob('*.wav')):
  k=p.stem
  if k=='room-send':continue
  y=take(k)
  trim=control.get(k,0.)
  if probe:
   ix=abs(y).max(1)
   active=ix>.00131
   t=ramp(len(y))-3.
   print(f'{k:9} {t[active].min():.2f}..{t[active].max():5.2f}   contribution {level(rms(y)):.2f} rms    active {level(rms(y[active])):.2f}   pk {level(ix.max()):.2f}    trim {trim:+.1f}')
  if k in balance:
   orig=y
   y=centre(y,balance[k])
   bus+=(y-orig)*.343
  if trim:bus+=y*((db(trim)-1)*.373)
  dry+=y*db(trim)
 early=reverb(bus,'stage')
 vault=reverb(bus,'dome')
 toRoom=db(-7.351)*rms(dry)/max(1e-8,rms(early))
 toVault=db(-13.96)*rms(dry)/max(1e-8,rms(vault))
 t=ramp(len(dry))-3.
 # Keep the hall tails alive even as the movement drops below the water.
 sub=smooth(t,17.38,18.68)*smooth(t,22.56,21.79)
 direct=dry*(1.-.42*sub[:,None])
 wet=early*toRoom+vault*toVault*(1.+sub[:,None]*.594)
 sound=direct+wet
 sound=hp(sound,31.,2);sound=bell(sound,398.,-1.03,.956)
 sound=bell(sound,2100.,-.71,.73)
 # Retain the low strings through the dive, a small amount of their high content passes through.
 submerged=lp(sound,1314,2)
 sound+=.61*sub[:,None]*(submerged-sound)
 gain=contour(t,[(-3.,-2.41),(1.74,-.664),(6.,-.968),(12.,-.421),(16.34,.268),(18.43,-.114),(21.4,.491),(24.8,-1.2),(30.17,-.594),(34.,.17),(37.,-.22),(41.,-1.),(46.35,-.571),(51.9,.368),(54.14,.75),(59.812,.4)])
 cut=slice(samples(3),samples(63))
 sound*=np.exp2(gain[:,None]*.1660964)
 v=envelope(sound[cut],.584,1.493)
 v=scale(v,-22.05)
 if probe:
  print('DRY ROOM   ',level(rms(dry)),level(rms(wet)))
  info(name,v,True)
 save(name,v,False)
 return v
if __name__=='__main__':
 orchestra("scored2",levels={'drum':-.04,'bass':-1.18,'harp':-.09,'oboe':-.537,'vln':1.56,'bell':1.06,'viola':.232,'cp':.081,'vt':.58,'plain':-.148,'flute':-.21,'horn':-.59,'bassoon':.78})
