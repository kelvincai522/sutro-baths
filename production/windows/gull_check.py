from flights import *
from pathlib import Path
P=Path(__file__).resolve().parent/'ground'/'reef'/'sheet'
d=np.load(P/'grid.npz')
def check():
 f=np.arange(1,289)
 g=np.array([flight(i,f)[0] for i in range(5)])
 x,y,z=np.moveaxis(g,-1,0)
 clear=np.linalg.norm(g[:,:,:2]-[-72.99,-19.78],axis=-1)
 print('Mast',clear.min(axis=1).round(2),'in plan. West wall',(-6.18-x.max(axis=1)).round(2))
 print('Across the pier rough minimum z',np.min(np.where((np.abs(y+22)<7),z,1e8),axis=1))
 i=np.searchsorted(d['x'],x);j=np.searchsorted(d['y'],y)
 dz=[]
 for k in range(len(f)):
  data=np.load(P/('sea%+04d.npy'%f[k]),mmap_mode='r')
  level=[data[max(0,m-3):m+3,max(0,n-3):n+3,0].max(initial=1.04) for n,m in zip(i[:,k],j[:,k])]
  dz.append(z[:,k]-level)
 print('Over the waves',np.round(np.min(dz,axis=0),3))
if __name__=='__main__':check()
