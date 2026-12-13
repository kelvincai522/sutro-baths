"""Relate projected positions of a fast moving foam edge to water column in camera space."""
from pathlib import Path
import numpy as np,sys
from math import *
rad=radians
D=Path(__file__).resolve().parent
S=D.parent/'strand'
def camera(f):
 u=(f-1)/287
 p=np.array((-30.89-42.13*u+22.97*u**2,-87.71+68.42*u+11.863*u**2,21.36-17.39*u+6.14*u*u))
 p+=np.array((.028*sin(10.8*u+2.4)+.0061*sin(25.87*u),.019*cos(9.46*u)+.0038*sin(23.559*u),.038*sin(11.43*u-1.75)+.0096*cos(18.77*u)))
 yaw=rad(1.56+8.44*u+53.46*u*u-17.19*u**3+.094*sin(8.5*u))
 pitch=rad(-4.64-8.28*u+7.59*u*u-.23*sin(5.41*u)+.041*cos(16.45*u))
 roll=rad(.114-.67*sin(3.79*u)+.039*sin(20.94*u))
 forward=np.array([sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch)])
 ex=np.array([cos(yaw),-sin(yaw),0])
 ey=np.cross(ex,forward)
 M=np.stack([ex*cos(roll)+ey*sin(roll),-ex*sin(roll)+ey*cos(roll),forward])
 return p,M,(18.91+3.819*u*u*(3.-2.*u))*1536./36.
def project(w,q):
 p,m,l=q
 pts=(w-p)@m.T
 return (pts[:,:2]/pts[:,2:])*np.array([l,-l])+[768,432]
def here(f,x,y,folder=S/'field'):
 shell=np.load(S/'plates/shell.npz')
 surf=np.load(folder/('water%+04d.npy'%f)).astype('f').reshape(-1,4)
 hydro=np.load(S/'store'/'parade'/('wet%+04d.npy'%f)).reshape(3,-1).astype('f')
 pts=shell['p']
 pts[:,2]=surf[:,0]
 ux,vy=project(pts,camera(f)).T
 def mask(i,j):
  return (abs(ux-i)<19.)&(abs(vy-j)<2.75)&(shell['area']>.75)
 print(f,x,y,'pos, col p25/p50/p75, depth, pigment, live, spd, area')
 for d in (-17,-9,-5,0,4,8,12,16):
  m=mask(x,y+d)
  if not m.any():continue
  print(y+d,np.mean(pts[m],0).round(2), np.percentile((surf[:,0]-shell['bed'])[m],[25,50,75]).round(2), np.round([np.median(hydro[0,m]),np.median(surf[m,1]),np.median(surf[m,2]),np.mean(np.hypot(hydro[1,m],hydro[2,m])),len(pts[m])],2))
if __name__=='__main__':
 here(98,765.,800.)
 here(110,816.,819.)
