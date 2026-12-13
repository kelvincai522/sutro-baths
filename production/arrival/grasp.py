"""Fit phalanges to the ten-sided white-painted tube beside the spillway."""
import sys
sys.dont_write_bytecode=True
from brace import *
from brace import _norm,_dot,_unit
from scipy.optimize import least_squares
# Limb pressure follows the rail. Flexion and opposition are in the fitted wrist frame.
params=np.array([37.,-5.,5.,79.,68., 53.,36.,52.,35.,42.,28., .8,-8.,43.,24., -.5,-6.,52.,27., -3.,-6.,51.,28., -6.3,-8.,42.,23.])
std=np.array([6.,7.,8.,10.,11., 7.,6.,10.,10.,11.,11., 1.8,10.,13.,9., 1.3,10.,13.,9., 1.5,10.,12.,9., 2.,10.,12.,9.])
lo=np.array([24.,-19.,-20.,50.,36., 37.,22.,21.,12.,11.,7., -2.,-26.,17.,10., -4.,-26.,17.,10., -6.,-26.,17.,10., -10.,-26.,17.,10.])
hi=np.array([51.,14.,21.,105.,101., 65.,49.,67.,52.,61.,59., 6.,15.,75.,42., 2.,15.,77.,42., 0.,15.,77.,42., -3.,15.,77.,42.])
def parse(x):
 return mat(*x[:3]),np.r_[0.,x[3:5]],[x[5:11],*x[11:].reshape(4,4)]

def points(h,x,relax=False):
 M,r,fingers=parse(x)
 v,j=pose(h,fingers,M,relax=relax)
 return v+r,j+r

def softmin(v,k=.62):
 minimum=v.min()
 d=np.exp((minimum-v)/k)
 return np.sum(v*d)/np.sum(d)
def groups(h):
 cl=classes(h)
 wt=h.weights
 return [np.flatnonzero(cl==0)]+[np.flatnonzero((cl==j+1)&(wt[:,j,:2].sum(1)>.41)) for j in range(5)]+[np.flatnonzero((cl==j+1)&(wt[:,j,2]>.67)) for j in range(5)]
def optimize(h,x,tag,offset=None,niter=39):
 masks=groups(h)
 tops=[np.flatnonzero(h.weights[:,j,2]>.84) for j in range(5)]
 prior=np.array([.21, .8,.4,.4,.45,1.9, .2,.3,.3,.4,2.3])
 # Subdivide the contact surface for triangle-level checks under loaded pads.
 t=h.tri
 children=(h.weights.sum((1,2))[t].mean(1)>.09)|(h.ref[t,0].max(1)>36.)
 t=t[children]
 e=np.unique(np.sort(np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[0,2]])),axis=1),axis=0)
 def residual(x):
  v,j=points(h,x)
  if offset is not None:v+=offset@mat(*x[:3]).T
  d=cr(v)
  surf=(v[e[:,0],1:]+v[e[:,1],1:])*.5
  mid=(surf@N.T).max(-1)-APO
  # Penalize the largest inward excursion rather than all vertex offsets.
  near=np.array([softmin(d[g]) for g in masks])
  ext=np.vstack([v[g,1:].mean(0) for g in tops])
  target=np.array([[36.,4.],[-34.,3.],[-34.,-5.],[-34.,-2.],[-35.,9.]])
  eps=np.array([[7.,11.],[7.,9.],[7.,9.],[7.,9.],[9.,12.]])
  clip=np.r_[np.sort(np.minimum(d-.27,0.))[:32],np.sort(np.minimum(mid-.27,0.))[:22]]
  shape=(x-params)/std
  rates=x[11:].reshape(4,4)
  flex=(rates[:,3]-rates[:,2]*.54)/6.
  smooth=np.diff(rates[:,1:],axis=0)/[8.,9.,8.]
  return np.r_[shape*.81,flex*.51,smooth.ravel()*.61,(near-prior)/[1.4,3.,2.5,2.5,2.5,3.,.95,1.1,1.1,1.2,2.8],((ext-target)/eps).ravel(),clip*3.]
 result=least_squares(residual,x,bounds=(lo,hi),max_nfev=niter,diff_step=.0003,x_scale=std,ftol=.000002,verbose=0)
 xx=result.x
 print(tag,'iters',result.nfev,'cost',result.cost,'x',xx.round(4),flush=True)
 return xx

def inspect(h,x,m='',images=None):
 v,j=points(h,x,True)
 dx=cr(v)
 t=h.tri
 mid=v[t].mean(1)
 print(m,'min',dx.min().round(3),'mid',cr(mid).min().round(3),'digit clear',distances(h,v).round(2),'self',field(h,v),flush=True)
 print('pad contact',np.array([dx[g].min() for g in groups(h)]).round(3),'tips yz',tips(h,v)[:,1:].round(2).ravel(),flush=True)
 base=body(h.k).data['w'][h.ids,h.j]
 near=base[dx<2.]
 print('Near',len(near),near.min() if len(near) else None)
 report(h,v)
 if images is not None:images.extend(pane(h,v,None,m))

def experiment(tag='trial'):
 h=hands(body(601),9);x=params.copy()
 ims=[];inspect(h,x,'initial',ims)
 for j in range(3):
  offset=None
  if j:
   M,r,fingers=parse(x)
   raw,_=points(h,x)
   fitted,_=points(h,x,True)
   offset=(fitted-raw)@M
  x=optimize(h,x,j,offset,niter=52 if j==0 else 23)
  np.save(out/f'{tag}{j}.npy',x)
  inspect(h,x,str(j),ims)
 board(ims,tag,3)
if __name__=='__main__':experiment()
