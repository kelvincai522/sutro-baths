"""Exact separating-axis distances per projected triangle on each rail section."""
import sys
sys.dont_write_bytecode=True
import numpy as np
from stage import _unit,_norm,Study
from brace import N,APO,ORIGIN,RAD
P=np.column_stack((np.cos(np.pi*.2*np.arange(10)),np.sin(np.pi*.2*np.arange(10))))*RAD

def separate(q):
 # q has shape (N,3,2) in mm relative to the real rail centreline
 # and the constant cross-section P is also in mm.
 halfspace=(q@N.T).min(1)-APO
 d=np.roll(q,-1,axis=1)-q
 n=_unit(np.stack((d[:,:,1],-d[:,:,0]),-1))
 dots=(q[:,:,None,:]*n[:,None,:,:]).sum(-1)
 box=n@P.T
 outside=dots.min(1)-box.max(-1)
 inside=box.min(-1)-dots.max(1)
 allsep=np.c_[halfspace,outside,inside]
 i=allsep.argmax(1);r=np.arange(len(i))
 norm=N[np.minimum(i,9)]
 a=(i>=10)&(i<13);norm[a]=n[r[a],i[a]-10]
 b=(i>=13);norm[b]=-n[r[b],i[b]-13]
 return allsep[r,i],norm

def check(a,f,top=True,epsilon=.2):
 v,t,col=a.obj(f)
 z=2.092 if top else 1.722
 r=27. if top else 21.
 q=(v[:,1:]-[31.112,z])*1.e3
 mask=_norm(q)<(r+44.)
 faces=t[mask[t].any(1)]
 if len(faces)==0:return (1.e3,0,np.array([],int))
 values,n=separate(q[faces]*(27./r))
 values*=r/27.
 return (values.min(),np.count_nonzero(values<epsilon),np.unique(faces[values<epsilon]))

def press(h,v,margin=.135):
 # Leave room at the creases while preserving the shape of the pads.
 p=v.copy()
 for step in range(8):
  s,u=separate(p[h.tri,1:])
  ix=np.flatnonzero(s<margin)
  if not len(ix):break
  amounts=((margin-s[ix])+.025)[:,None]*u[ix]
  delta=np.zeros_like(p)
  tally=np.zeros(len(p),'f')
  for k in range(3):
   ids=h.tri[ix,k]
   np.add.at(delta[:,1:],ids,amounts);np.add.at(tally,ids,1.)
  delta/=np.maximum(1.,tally[:,None])
  p+=delta
 return p
if __name__=='__main__':
 from brace import hands,body,field,out
 from grasp import points
 h=hands(body(601),9)
 for k in (0,1,2):
  x=np.load(out/f'trial{k}.npy')
  v,j=points(h,x,True)
  s,n=separate(v[h.tri,1:])
  p=press(h,v)
  t,_=separate(p[h.tri,1:])
  print(k,'min raw',s.min(),'negative',np.count_nonzero(s<0.),'min pressed',t.min(),'near',np.count_nonzero(t<.50),'delta',_norm(p-v).max(),field(h,p))
