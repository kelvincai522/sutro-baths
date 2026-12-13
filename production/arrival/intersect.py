"""Quarter-frame contact scan for the two posed and fitted people."""
import sys
sys.dont_write_bytecode=True
from stage import out,_norm
from inside import pierce

from numba import njit
from scipy.spatial import cKDTree
import numpy as np
@njit(cache=True)
def tagged(v,tri,lo,hi,order,kind,test):
 hits=[]
 for ii in range(len(order)):
  i=order[ii]
  for jj in range(ii+1,len(order)):
   j=order[jj]
   if lo[j,0]>=hi[i,0]:break
   if not test[kind[i],kind[j]]:continue
   if lo[j,1]>=hi[i,1] or hi[j,1]<=lo[i,1] or lo[j,2]>=hi[i,2] or hi[j,2]<=lo[i,2]:continue
   a,b,c=tri[i];p,q,r=tri[j]
   if a==p or a==q or a==r or b==p or b==q or b==r or c==p or c==q or c==r:continue
   if pierce(v[a],v[b],v[p],v[q],v[r]) or pierce(v[b],v[c],v[p],v[q],v[r]) or pierce(v[c],v[a],v[p],v[q],v[r]) or pierce(v[p],v[q],v[a],v[b],v[c]) or pierce(v[q],v[r],v[a],v[b],v[c]) or pierce(v[r],v[p],v[a],v[b],v[c]):
    hits.append((i,j))
 return hits

def count(v,t,kinds,test):
 pts=v[t]
 lo=pts.min(1);hi=pts.max(1)
 hits=tagged(np.ascontiguousarray(v,'d'),np.ascontiguousarray(t,'i'),np.ascontiguousarray(lo,'d'),np.ascontiguousarray(hi,'d'),np.argsort(lo[:,0]),kinds,test)
 return np.asarray(hits,int).reshape(-1,2)
