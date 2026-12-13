"""Short wet hair over the visible crown, behind the ears and above the nape."""
import numpy as np
from grooming import ramp
def nape(o,sc,seed):
 rng=np.random.default_rng(seed+218)
 raised=(o.key=='bm06')
 for region in range(3):
  n,group,steps=[(151,7,19),(196,5,14),(62,3,12)][region]
  m=n*group
  f=np.linspace(0.,1.,steps)[None,:]
  def locks(a):return np.repeat(a,group)[:,None]
  if region==0:
   U=locks(np.linspace(-.996,.996,n)+rng.normal(0,.006,n))
   V=locks(rng.uniform(.935,1.959,n))
   ext=locks(rng.uniform(.87,1.733,n))
   drift=U*.077
   end=U*-.069
  elif region==1:
   U=locks(np.linspace(.651,1.195,n)*rng.choice([-1.,1.],size=n))
   V=locks(rng.uniform(.424,1.991,n))
   ext=locks(rng.uniform(.804,1.706,n))
   drift=-.125*U
   end=.114*U
  else:
   U=locks(rng.uniform(-.934,.934,n))
   V=locks(rng.uniform(1.135,2.22,n))
   ext=locks(rng.uniform(.56,1.068,n))
   drift=U*-.15
   end=U*-.111
  origin=U+rng.normal(0.,.0102,(m,1))
  vv=V+rng.normal(0.,.03,(m,1))
  start=vv
  finish=np.minimum(2.919, start+ext+rng.normal(0,.061,(m,1)))
  curve=np.sin(f*np.pi)
  pitch=rng.uniform(0.,2.*np.pi,(m,1))
  t=f*(finish-start)+start
  u=origin+(drift+locks(rng.normal(0.,.065,n)))*curve+end*f*f
  u+=.0263*np.sin(1.712*t+U*7.34)+.008*np.sin(3.52*f*np.pi+pitch)*curve
  u+=.022*np.cos(3.1*t+U*5.91)*curve
  u=u.clip(-1.222,1.222)
  length=locks(rng.uniform(1.05,2.61,n)) +(.694 if raised else 0.)+rng.normal(0.,.181,(m,1))
  if region==2:length+=rng.uniform(.468,3.04,(m,1))
  offset=length*np.maximum(curve,0.)**.718
  offset+=.124*np.sin(f*2.6*np.pi+pitch)
  offset-=1.594*(1.-ramp(f,0.,.19))+(2.4 if raised else 1.75)*ramp(f,.713,1.)
  pts=sc.at(u,t,offset=offset,k=1.)
  radius=rng.uniform(.095,.318,(m,1))*(.001191 if region<2 else .000784)
  radius=radius*(.427+.573*ramp(f,0.,.251))*(1.-.958*ramp(f,.611,1.))
  o.strands(pts,radius,rng.choice([0,1,2,3],m,p=[.394,.369,.193,.044]),n=3)
