"""Mechanical response of the camera platform to a cross-wind.
Evaluate from pre-roll, not from the beginning of any rendered range.
Only final keys go into the project. Angles in radians, travel in metres.
"""
import numpy as np
from math import pi
HZ=240.
def response(signal,f,zeta):
 y=np.empty_like(signal);q=v=0.
 omega=2.*pi*f
 for i,val in enumerate(signal):
  v+=(omega**2*(val-q)-2.*zeta*omega*v)/HZ
  q+=v/HZ;y[i]=q
 return y
def movement():
 t=np.arange(-720,3601)/HZ
 # Pressure on the carriage and on the head are related. The smaller
 # eddies are smoothed independently by their different suspensions.
 rng=np.random.default_rng(169519)
 def push(freq,damping=.72):
  a=response(rng.normal(size=len(t)),freq,damping)
  return (a-a.mean())/max(a.std(),1.e-6)
 def pulse(arrival,width):
  return np.exp(-.5*((t-arrival)/width)**2)
 gusts=.59+.55*pulse(4.24,.92)+.42*pulse(7.03,.72)+.597*pulse(10.94,.63)-.08*pulse(1.38,.53)
 lateral=(.616*push(1.56)+.158*push(3.66)+.797*pulse(3.763,.472)+.722*pulse(10.19,.37))*gusts
 vertical=(.531*push(1.94)+.124*push(3.358)+.161*lateral)*gusts
 pull=(.452*push(1.727)+.154*push(2.374)+.116*lateral)*gusts
 dx=.0113*response(lateral,.631,.562)
 dy=.00817*response(pull,.761,.637)
 dz=.01242*response(vertical,.676,.527)
 # The moving base is stabilised. An inertial high-pass leaves
 # displacement through turns and a brief return after each gust.
 def steer(force,corner,amount):
  demand=response(force,corner,.612)
  error=demand-response(demand,.726,.854)
  return error*np.deg2rad(amount)
 ax=steer(.634*lateral-.099*pull+.256*push(2.327)*gusts,2.191,.0863)
 ay=steer(-.717*vertical-.128*pull+.177*push(2.738)*gusts,1.884,.0769)
 az=steer(-.426*lateral+.275*vertical-.124*pull+.136*push(1.791)*gusts,1.212,.0584)
 return np.stack([dx,dy,dz,ax,ay,az],axis=1)
TABLE=movement()
def sample(f):
 value=(f-1.)*(HZ/24.)+720.
 lo=int(np.floor(value))
 a=value-lo
 return TABLE[lo]*(1.-a)+TABLE[lo+1]*a
