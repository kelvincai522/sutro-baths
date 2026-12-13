from pathlib import Path
import numpy as np,sys,json
root=Path.cwd()
sys.path.insert(0,str(root))
from frustum import projection
import boweye
cam=boweye.path()
actor=np.load(root/'geometry'/'perf'/'longpool_touch.npz')
labels=actor['names']
if __name__=='__main__':
 pts=actor['p']
 print(pts.shape)
 ids=[i for i,name in enumerate(labels) if any(name.startswith(tag) for tag in ['breast','slow','overarm'])]
 for i in ids:
  q=[]
  for f in (236,259,279,300,320,345,370,389):
   x,y,d=projection(pts[i,f-1,1],cam[f-1])
   q.append(f'{x:.2f},{y:.2f}' if -.13<x<1.13 and -.1<y<1.12 and d>0 else '-')
  if set(q)!={'-'}:print(i,labels[i],*q)
