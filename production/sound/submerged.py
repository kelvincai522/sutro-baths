"""An acoustic point of view that also passes through the surface.
Voices and wood recede at the meniscus. Bubbles, the nearby swimmer's pulls
and the low-frequency wash move in position under water.
"""
from ambient import *
ENTER=18.602
LEAVE=21.852
def wet(t):
 return smooth(t,ENTER-.125,ENTER+.126)*smooth(t,LEAVE+.123,LEAVE-.133)
def depth(t):
 return np.float32(np.maximum(0.,-np.interp(t,MOTION_TIMES,CAM[:,2]))/1.197)
def restriction(a):
 t=ramp(len(a))
 d=wet(t)
 # Above-air sound enters through the interface at a much lower level.
 deep=lp(a,618,2)*.094
 wave=lp(a,2315,1)
 here=d[:,None]
 a+=.66*(smooth(t,ENTER-.271,ENTER)*smooth(t,LEAVE+.341,LEAVE))[:,None]*(wave-a)
 z=a*np.sqrt(1.-here)+deep*here
 return z
def bubbles():
 rng=np.random.default_rng(263267)
 u=rng.uniform
 b=Hall('fluid')
 v=subject('featured',0,1)
 start=ENTER-.644;dur=5.31
 t=ramp(samples(dur))+start
 # Wake billowing out of the preceding impact.
 for name,at,k,amp in [('foam',18.283,0,-38.7),('residual',18.74,1,-41.61),('in the light',20.46,2,-46.8),('shoal',21.39,3,-44.6)]:
  p=[(12.87,42.74,-.378),(11.276,42.657,-.56),(9.667,44.786,-.62),(12.137,46.751,-.52)][k]
  mass=cloud(rng,1.684,[713,245,122,264][k],[.00416,.003106,.00175,.00203][k],[.493,.247,.34,.287][k],.934,True)
  b.place(at,p,lp(mass,[3300,3721,5600,3882][k]),amp,medium='water',tag=name,width=1.2,send=.54,falloff=.685,dt=.116)
 # Tiniest rush of water past each sweeping arm and flutter kick.
 for j in [7,8,11,12]:
  limb=subject('featured',0,j)
  vel=np.linalg.norm(np.gradient(cast('featured')[0][0,:,j],axis=0)*24.,axis=-1)
  gain=np.interp(t,MOTION_TIMES,vel)
  vertical=limb(t)[:,2]
  force=np.power(np.clip(gain/3.1,0.,2.3),1.257)*smooth(vertical,.127,-.164)
  sw=noise(rng,dur,64.,339.)
  sw+=noise(rng,dur,306,1621.,2)*.241
  sw*=np.float32(force)
  b.place(start,limb,sw,-38.04-(j>=11)*3.44,medium='water',tag='sweep %d'%j,width=.52,send=.264,dt=.133,falloff=.812)
 # Fine bubbles on the port and an elastic low front to the sound.
 tone=stereo(dur)
 for channel in [0,1]:
  x=noise(rng,dur,37.,102.,4)+.351*noise(rng,dur,99.,418.,3)
  tone[:,channel]=x
 mot=np.float32(np.linalg.norm(np.gradient(CAM[:,:3],axis=0),axis=1)*24.)
 pressure=depth(t)+.41*smooth(np.interp(t,MOTION_TIMES,mot),1.62,2.875)
 tone=lp(pan(tone,p=.06,width=.56),1061.,2)*(.271+.671*pressure[:,None])
 add(b.direct,start,scale(tone,-33.65))
 # Undercurrent, criss-crossing breaths.
 diffuse=stitch(rng,['loop_bubbles_02','loop_bubbles_1'],dur,.762,.104)
 z=bell(diffuse,548.,-1.81,.791)
 z=lp(z,1764.,2)
 z*=contour(t,[(18.07,.061),(18.741,1.51),(19.307,.782),(19.889,1.27),(20.799,.325),(21.347,.461),(21.78,.829),(22.5,.156)])[:,None]
 add(b.direct,start,scale(z,-37.128))
 # An air pocket at the lens as it crosses the water. Independent left and right edges.
 for at,dirn in [(ENTER,1),(LEAVE,-1)]:
  span=1.524;relative=ramp(samples(span))-.366
  s=stereo(span)
  for l in range(2):
   x=ripple(rng,noise(rng,span,38,202,3),slow=.113,hi=12)*puff(relative,.046*dirn,.085,.192)
   x+=noise(rng,span,219,907,3)*.389*puff(relative,.013,.047,.123)
   x+=noise(rng,span,751,2471)*.104*puff(relative,.038,.021,.163)
   s[:,l]=x
  add(s,.302,at_peak(cloud(rng,.849,436,.003961,.189,.897,True),-8.69))
  q=at_peak(hp(pan(s,width=.551),32.,3),-25.18 if dirn==1 else -27.738,dt=.16)
  add(b.direct,at-.366,q)
 b.print()
 plate=b.direct+b.early+reverb(b.send,'below',seed=4451)
 plate+=reverb(hp(b.direct,155),'below',seed=238)*.16
 plate=lp(plate,3890,2)
 wt=wet(ramp(len(plate)))
 plate*=np.sqrt(wt)[:,None]
 plate=hp(plate,39.,3)
 save('field/sub',plate,True)
 window=plate[samples(18.602):samples(21.853)]
 info('underwater only',window,True)
def crossings():
 rng=np.random.default_rng(8714)
 x=stereo()
 for tm,rate,vol in [(ENTER-.138,.823,-30.26),(LEAVE-.143,1.266,-31.47)]:
  entry=tm<20
  z=stereo(1.326)
  pos=[-.61,.479,-.841,.283] if entry else [.514,-.542,.387,-.4]
  for j,dt in enumerate([0.,.033,.061,.096]):
   q=take(rng.choice([2,7,8,13,16,17]),rate*rng.uniform(.642,1.14),hicut=11081.)
   add(z,dt,at_peak(pan(q,pos[j],1.),-3.61-j*2.167))
  t=ramp(len(z));surf=noise(rng,sec(z),151.,681.)
  surf+=.645*noise(rng,sec(z),531.,4176.)
  add(z,.011,pan(surf*puff(t,.13,.046,.116),-.123))
  q=at_peak(hp(z,59,2),vol,dt=.139)
  add(x,tm,q)
 # One small run of water drains off the upper left as the camera clears the waves.
 for dt in [.083,.117,.184,.249,.347,.641]:
  q=take(rng.choice([1,5,6,12,13,14,15]),rng.uniform(.826,1.56),clip=rng.uniform(.083,.231),hicut=10419.)
  bias=-.523 if dt>.163 else .467
  add(x,LEAVE+dt,at_peak(pan(q,bias,.47),-40.84-dt*14.41,dt=.041))
 x=restriction(x)
 save('field/cross',x,True)
if __name__=='__main__':
 bubbles();crossings()
