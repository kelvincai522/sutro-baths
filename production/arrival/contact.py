"""Separate the sewn seams and cutaway anatomy from exposed limb intersections."""
import sys
sys.dont_write_bytecode=True
from motion import Player
from practice import *
from stage import _norm,_dot,_unit
from collision import probe,kinds
from intersect import count
from anconeus import combined
from clearance import check

def inspect(a,f,part=None):
 v=a.obj(f)[0]
 t,m=a.t,a.m
 w=a.w[t].mean(1)
 cat=kinds(a)
 if part is None:part=cat>0
 chk=np.zeros((8,8),bool)
 for key in [13,14,15,16,17,23,24,25,26,27]:
  i,j=divmod(key,10);chk[i,j]=chk[j,i]=True
 h=count(v,t[part],cat[part],chk)
 h=np.flatnonzero(part)[h]
 A,B=h.T;flip=cat[A]>=3
 A,B=np.where(flip,B,A),np.where(flip,A,B)
 # Geometry indices on side A are cloth, side B is skin.
 groups=np.unique(np.c_[m[A],w[B].argmax(1)],axis=0)
 i=a.index(f)
 print(f,'cloth contact pairs',len(h))
 q=[]
 for c,r in groups:
  within=(m[A]==c)&(w[B].argmax(1)==r)
  body=t[B[within]]
  garment=t[A[within]]
  p=v[body.reshape(-1)]
  z=p.mean(0)-a.wskel[i,r]
  edge=_norm(p-a.wskel[i,r])
  print('m%02d'%c,a.names[r],len(body),'triangles','anchor (mm)',(z*1000).round().astype(int),'reach',(edge.max()*1000).round(),'skin ids',body.min(),body.max())
  q.extend(body.ravel())
 return np.array(q)

def trial(k,ff,elbow=True):
 p=Player(k,np.array(ff,dtype=float));armature(p)
 t=correction(k,p.f)
 if elbow:t=combined(p,t)
 return p,generate(p,t)
if __name__=='__main__':
 times=np.array([154,161,168,173,179,183,190,195,198,201,204,207,210],float)
 p,a=trial(601,times)
 inspect(Study('base',601),154)
 for f in times:
  b=probe(a,f,True)
  print(f,b)
  if f in (154,173,190,201,204):inspect(a,f)
