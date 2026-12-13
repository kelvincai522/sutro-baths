"""A left hand curling softly around the 54 mm tube beside the warm plunge."""
import sys
sys.dont_write_bytecode=True
from digits import *
from digits import _x,_y,_z,_norm,_unit,_dot,_ramp
from inside import field
from stage import paint,board,text,Study
from anatomy import angle
import numpy as np
import math
from scipy.optimize import least_squares,minimize
RAD=27.
APO=RAD*np.cos(np.pi/10.)
ANG=np.pi*.1+np.arange(10)*np.pi*.2
N=np.c_[np.cos(ANG),np.sin(ANG)]
ORIGIN=np.array([30.485,31.112,2.092])
BASE=np.array([[0.,-1.,0.],[-1.,0.,0.],[0.,0.,-1.]])
def mat(tilt,yaw,roll):return _z(yaw)@_x(tilt)@BASE@_x(roll)
def cr(v):
 d=v[...,1:]@N.T
 return d.max(-1)-APO
def circle(v):return _norm(v[...,1:])-RAD
def pose(h,fig,M,relax=True):
 if relax:pts,joints=fitpose(h,fig)
 else:pts,joints=apply(h,[np.asarray(a) for a in fig])
 return pts@M.T,joints@M.T
def station(v,y):
 # Lower the hand along the vertical to the first facet that can support the palm.
 t=v[:,1:]
 n=N[N[:,1]>.05]
 rise=(APO-(t[:,0,None]+y)*n[:,0])/n[:,1]
 outside=(abs(t[:,0]+y)>=RAD)
 rise[outside]=-1.e5
 z=(rise.min(1)-t[:,1]).max()
 return np.array([0.,y,z])
def tips(h,v):
 return np.vstack([v[h.weights[:,j,2]>.84].mean(0) for j in range(5)])
def classes(h):
 y=h.weights.sum(2)
 out=y.argmax(1)+1
 out[y.max(1)<.45]=0
 return out
def distances(h,v):
 regions=classes(h)
 d=cr(v)
 return np.array([d[regions==j].min() for j in range(6)])
def props(where):
 # Segment through the real painted handrail, in mm.
 phi=np.pi*.2*np.arange(10)
 p=np.c_[np.zeros(10),np.cos(phi)*RAD,np.sin(phi)*RAD]
 v=np.vstack([p+[-204.,0,0],p+[204.,0.,0.]])
 a=np.arange(10);b=(a+1)%10
 t=np.vstack((np.c_[a,b,b+10],np.c_[a,b+10,a+10]))
 return v,t,np.tile([117,145,169],(len(t),1))
def pane(h,v,mats,label,span=238):
 mesh=(v,h.tri,np.tile([224,161,114],(len(h.tri),1)))
 out=[]
 for ax in ((1.,.15,.18),(-1.,-.05,.03),(-.12,-.98,.25)):
  im=paint([mesh,props(0)],np.array([0,22,6]),409,268,span,axis=ax,ss=2)
  if not out:im=text(im,label)
  out.append(im)
 return out
def probe(h,fingers,trials,tag='grip'):
 ims=[]
 cl=classes(h)
 for tilt,yaw,roll,y in trials:
  M=mat(tilt,yaw,roll)
  v,j=pose(h,fingers,M)
  origin=station(v,y);v+=origin;j+=origin
  d=cr(v)
  lead=d.argmin()
  print('Tilt,yaw,roll',tilt,yaw,roll,'wrist',origin.round(2),'first contact',cl[lead],(v[lead]).round(1),'clearance',distances(h,v).round(1),'tips',tips(h,v)[:,1:].round().astype(int).ravel())
  ims+=pane(h,v,None,str((tilt,yaw,roll,y)))
 board(ims,tag,3)

support=[[35,37,14,15,-5,10],[.6,24,47,24],[-.5,25,50,27],[-2.5,28,51,27],[-6,27,48,24]]
if __name__=='__main__':
 h=hands(body(601),9)
 probe(h,support,[(25,0,0,83),(25,0,0,68),(25,-11,0,73),(36,0,0,80),(36,0,0,68),(36,12,0,68),(43,-9,4,76)])
