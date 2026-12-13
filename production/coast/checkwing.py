from pathlib import Path
import numpy as np,windline as w
from scipy.spatial import cKDTree
from shoreflight import path,flight
for nm in ['revetment','lobos','reef']:
 v=np.load('coast/'+nm+'_ground.npz')['v']; t=cKDTree(v)
 for i in range(6):
  a,b=(w.interval(i) if i<2 else flight(i-2)); f=np.arange(a,b+.1,.25)
  pts=w.early(i,f)[0] if i<2 else path(i-2,f)[0]
  d=t.query(pts)[0]
  print(nm,i,round(d.min(),3),f[d.argmin()],pts[d.argmin()].round(2))
  assert d.min()>.99
