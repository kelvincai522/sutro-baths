from pathlib import Path
import numpy as np,sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from westwind import FRAMES,track
P=Path(__file__).resolve().parent.parent/'ground'
q=P/'reef'/'sheet'
grid=np.load(q/'grid.npz')
x=grid['x'];y=grid['y']
f=np.arange(1,289)
poses=np.stack([track(i).xyz for i in range(5)])
g=poses[:,np.searchsorted(FRAMES,f)]
height=[];low=[];nearest=[]
for j,frame in enumerate(f):
 src=np.load(q/('sea%+04d.npy'%frame),mmap_mode='r')
 if j==0:print(src.shape)
 # Conservative local maximum sampled from the grid inside a square
 # extending 1.5 m from each breast, plus at least one more grid point.
 vals=[]
 for k in range(5):
  a,b,c=g[k,j]
  x0,x1=np.searchsorted(x,[a-1.5,a+1.5])
  y0,y1=np.searchsorted(y,[b-1.5,b+1.5])
  if y1>0:
   vals.append(max(1.03,float(np.max(src[max(0,y0-1):y1+1,max(0,x0-1):x1+1,0],initial=1.03))))
  else:
   vals.append(1.03)
 height.append(vals)
height=np.array(height).T
gap=g[:,:,2]-height
print('water min centre clearance',gap.min(1),'minimum frame',gap.argmin(1)+1,'crest (m)',height.max(1))
print('armoured wall centre clearance (m)',-6.18-g[:,:,0].max(1))
print('mast clearance (m)',np.linalg.norm(g[:,:,:2]-[-72.99,-19.78],axis=2).min(1))
print('closest between birds (m)',min((np.linalg.norm(poses[i]-poses[j],axis=1).min(),i+1,j+1) for i in range(5) for j in range(i)))
for n in ('point_lobos','flag_rock'):
 from scipy.spatial import cKDTree
 v=np.load(P/'model'/(n+'.npz'))['v']
 tree=cKDTree(v)
 dist,_=tree.query(g)
 print(n,'nearest vertex distance m',dist.min(1))
 del v,tree
