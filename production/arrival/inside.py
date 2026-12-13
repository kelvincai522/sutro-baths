"""Exact disjoint triangle edge crossings to find creases folding through themselves."""
import sys,os
sys.dont_write_bytecode=True
from stage import _norm,_dot,_unit
import numpy as np
from numba import njit
@njit(cache=True)
def pierce(p,q,a,b,c):
 d0=q[0]-p[0];d1=q[1]-p[1];d2=q[2]-p[2]
 e0=b[0]-a[0];e1=b[1]-a[1];e2=b[2]-a[2]
 f0=c[0]-a[0];f1=c[1]-a[1];f2=c[2]-a[2]
 t0=p[0]-a[0];t1=p[1]-a[1];t2=p[2]-a[2]
 u0=d1*f2-d2*f1;u1=d2*f0-d0*f2;u2=d0*f1-d1*f0
 det=e0*u0+e1*u1+e2*u2
 if abs(det)<1.e-18:return False
 u=(t0*u0+t1*u1+t2*u2)/det
 if u<=1.e-7 or u>=1.-1.e-7:return False
 v0=t1*e2-t2*e1;v1=t2*e0-t0*e2;v2=t0*e1-t1*e0
 v=(d0*v0+d1*v1+d2*v2)/det
 if v<=1.e-7 or u+v>=1.-1.e-7:return False
 t=(f0*v0+f1*v1+f2*v2)/det
 return t>1.e-7 and t<1.-1.e-7
@njit(cache=True)
def check(v,tri,lo,hi,order):
 hits=[]
 for ii in range(len(order)):
  i=order[ii]
  for jj in range(ii+1,len(order)):
   j=order[jj]
   if lo[j,0]>=hi[i,0]:break
   if lo[j,1]>=hi[i,1] or hi[j,1]<=lo[i,1] or lo[j,2]>=hi[i,2] or hi[j,2]<=lo[i,2]:continue
   a,b,c=tri[i];p,q,r=tri[j]
   if a==p or a==q or a==r or b==p or b==q or b==r or c==p or c==q or c==r:continue
   if pierce(v[a],v[b],v[p],v[q],v[r]) or pierce(v[b],v[c],v[p],v[q],v[r]) or pierce(v[c],v[a],v[p],v[q],v[r]) or pierce(v[p],v[q],v[a],v[b],v[c]) or pierce(v[q],v[r],v[a],v[b],v[c]) or pierce(v[r],v[p],v[a],v[b],v[c]):
    hits.append((i,j))
 return hits
def crossing(v,t):
 q=v[t]
 lo=q.min(1);hi=q.max(1)
 return np.array(check(np.ascontiguousarray(v,'d'),np.ascontiguousarray(t,'i'),np.ascontiguousarray(lo,'d'),np.ascontiguousarray(hi,'d'),np.argsort(lo[:,0])),int).reshape(-1,2)
def field(h,pts):
 hits=crossing(pts,h.tri)
 if not len(hits):return 'clean'
 ids=np.unique(h.tri[hits])
 labels=h.weights[ids].reshape(len(ids),15).argmax(1)
 a,b=np.unique(labels,return_counts=True)
 return (len(hits),{f'{i//3+1}.{i%3+1}':int(n) for i,n in zip(a,b)})
if __name__=='__main__':
 from fingerfit import hand,poseat
 h=hand()
 for lab,p in [('base',h.base),('ref',h.ref),('now',h.now),('after',h.now+h.move)]:
  print(lab,field(h,p))
 for f,(p,old,j) in zip(range(959,1025,3),poseat(h,range(959,1025,3))):print(f,field(h,p))
