"""Ground plan and master marks shared by animation, camera and surfaces."""
from math import cos, sin,pi
import numpy as np
D=1.23
P=4.89
DIVIDERS=np.linspace(31.3,78,6)
SLIDES=[(46.64,13.86,P+.09,pi,6.65),(11.735,81.2,P+.12,-pi*.5,6.52)]+[(23.97,float(y+4.69),h,0.,l) for y,h,l in zip(DIVIDERS[:5],(4.76,4.85,4.67,4.92,4.72),(5.88,6.,5.635,6.11,5.81))]
BOARDS=[(22.54,27.66,1.5,pi,3.45),(22.54,42.716,1.47,pi,3.71),(22.54,56.07,1.55,pi,3.55),(22.54,68.72,1.48,pi,3.6),(20.245,81.33,P+.13,-pi/2,3.26),(33.61,22.57,1.52,-pi/2,3.58),(24.11,22.57,1.46,-pi/2,3.61),(35.621,77.85,1.42,-pi/2,2.87),(40.382,31.48,1.49,pi/2,3.38)]
def bed(h,L,u):
 # x along slope, z height. Endpoints horizontal to lead into the pool.
 zmin=.148
 start=.085;end=.629
 d=(h-zmin)/(.5*start+end-start+.5*(1-end))
 if u<0:return u*L,h
 if u<=start:z=h-.5*d*u*u/start
 elif u<end:z=h-d*(u-.5*start)
 elif u<=1:z=zmin+.5*d*(1-u)**2/(1-end)
 else:z=zmin
 return u*L,z
def local2world(base,x,y):
 X,Y,h,a,L=base
 return X+cos(a)*x-sin(a)*y,Y+sin(a)*x+cos(a)*y
# Launch cues, in seconds. Both the performers and the boards use these.
BOUNCE={0:6.46833333333,1:16.44,3:53.82,5:.923,4:33.777}
def recoil(t,board=1):
 return (.089 if board<4 else .056)*(np.exp(-((t+.135)/.113)**2)-.422*np.sin(np.maximum(t+.026,0)*27)*np.exp(-np.maximum(t+.026,0)*5.27))
RING_Y=62.43
DROP=24.81
def pendulum(t):
 # The tensioned pair pivots from the common beam. After release, the empty
 # rings continue to swing under their own weight at a slightly higher frequency.
 e=np.maximum(0,t-DROP)
 return .167*np.sin(1.324*(t-DROP)+.421+.153*e)*np.exp(-e*.147)
# Shared angle for the chair and its occupant
def seat_angle(i,j,side):
 from random import Random
 return Random(1944+661*i+131*j+13*side).uniform(-.361,.319)
