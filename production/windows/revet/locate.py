from pathlib import Path
import sys
D=Path(__file__).resolve().parent;W=D.parent;S=W/'strand'
sys.path[:0]=[str(W/'draught'),str(S),str(W)]
from survey import *
import numpy as np
def wpos(f,xy,z):
 p,m,l=camera(f)
 q=((np.array(xy)-[768.,432.])/[l,-l])
 ray=m.T@np.r_[q,1.]
 r=(z-p[2])/ray[2]
 return p+r*ray
if __name__=='__main__':
 d=np.load(S/'chips.npz')
 s=np.load(S/'plates/shell.npz')
 print(list(d),d['v'].min(0),d['v'].max(0),d['f'].shape)
 print(s['x'][[0,-1]],s['y'][[0,-1]],s['p'].shape)
 for f in (86,103,121):
  print(f,camera(f)[0].round(1))
  for x,y in [(125,732),(295,714),(470,722),(680,697),(925,665)]:
   print((x,y),np.round(wpos(f,[x,y],1.),2))
