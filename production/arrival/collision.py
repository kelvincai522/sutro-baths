"""Surface tests on the real posed bodies near the horizontal rails."""
import sys
sys.dont_write_bytecode=True
import numpy as np
from stage import Study,_norm,_dot,_unit
from intersect import count
from inside import crossing
from scipy.spatial import cKDTree

# The two tubes have ten flat facets apiece.
def tube(p,top=True):
 y0=31.112
 z0=2.092 if top else 1.722
 r=.027 if top else .021
 ang=np.pi*.1+np.arange(10)*np.pi*.2
 q=p[...,None,1:]-[y0,z0]
 return np.max(q[...,0]*np.cos(ang)+q[...,1]*np.sin(ang),axis=-1)-r*np.cos(np.pi*.1)

def kinds(a):
 t=a.t;w=a.w;m=a.m;v=a.v
 kind=np.zeros(len(t),int)
 arm=w[:,7:10].sum(1)+w[:,14:17].sum(1)
 hand=w[:,9]+w[:,16]
 z=v[t,2].mean(1)
 near=(z>-.42)&(z<.66)
 cloth=m>=6
 armcloth=cloth&(arm[t].mean(1)>.34)
 skin=m==0
 kind[cloth&near]=1
 kind[armcloth]=2
 kind[skin&near]=3
 for j in (9,16):
  kind[skin&(w[t,j-1].mean(1)>.59)]=6 if j==9 else 7
  kind[skin&(w[t,j].mean(1)>.18)]=4 if j==9 else 5
 return kind
def probe(a,f,extras=False):
 v=a.posed[a.index(f)].astype(float)
 t=a.t
 cat=kinds(a)
 active=cat>0
 check=np.zeros((8,8),bool)
 for key in [14,15,16,17,24,25,34,35,36,37,44,45,47,55,56,67]:
  m,n=key//10,key%10;check[m,n]=check[n,m]=1
 if extras:
  for key in (11,12,13,22,23,26,27):
   m,n=key//10,key%10;check[m,n]=check[n,m]=1
 h=count(v,t[active],cat[active],check)
 x=np.sort(cat[active][h],axis=1)
 codes,nums=np.unique(x[:,0]*10+x[:,1],return_counts=True)
 result=dict(zip(codes.tolist(),nums.tolist()))
 if a.k==601:
  for name,top in (('upper',True),('lower',False)):
   result[name]=round(float(tube(v,top).min()*1.e3),3)
 return result
def samples(tag):
 for k,ff in ((485,(145,150,155,160,165,170,175,180,190,200,210,214)),(601,(145,150,158,165,174,179,183,188,192,198,200,206,210,214))):
  a=Study(tag,k)
  print(tag,k)
  for f in ff:print(f,probe(a,f,True))
if __name__=='__main__':samples(sys.argv[1] if len(sys.argv)>1 else 'base')
