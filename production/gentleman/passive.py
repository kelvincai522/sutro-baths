"""Anatomical relaxation at the passive fingertips."""
import sys
sys.dont_write_bytecode=True
import numpy as np
from draw import Frames,_norm,_unit,out
from inside import crossing
from knucklemotion import relax
from perch import _ramp

def records():
 a=Frames('base')
 b=np.load(out/'bind.npz')
 for k,j in ((142,16),(141,9),(141,16)):
  w=a.w[k];v=a.db[f'{k}v'].astype(float);tri=a.tri[k];ma=a.mat[k]
  t=tri[(w[tri,j]>.12).all(1)&(ma==1)]
  ids=np.unique(t)
  p=v[ids]
  q=b[f'{k}Palms {k}'][ids].astype(float)
  e=b[f'{k}Expression {k}'][ids].astype(float)
  t=np.searchsorted(ids,t)
  mask=_ramp(w[ids,j],.62,.99)
  yield k,j,ids,p,q,e,t,mask

def repair(p,q,e,t,mask,amt=.915):
 target=p+amt*q+.61*e
 y=p+relax(p,target,mask,t,None,steps=13)
 angle=y-p-q-.61*e
 return angle*mask[:,None]

if __name__=='__main__':
 for k,j,ids,p,q,e,t,mask in records():
  for amp in (1.,.94,.87,.82,.76):
   delta=repair(p,q,e,t,mask,amp)
   print(k,j,amp,'max mm',round(_norm(delta).max()*1000.,2),'overlaps',[len(crossing(p+q+e*h+delta,t)) for h in (0.,.25,.5,.75,1.)])
