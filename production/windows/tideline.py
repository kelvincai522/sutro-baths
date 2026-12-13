"""Interpolate the terrain directly onto the water grid.
Used only on the pocket beach facing the Cliff House. The beach slopes
continually below the toe of the shallow-water calculation.
"""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
ROOT=Path(__file__).resolve().parent/'ground'
S=ROOT/'reef'/'sheet'
OUT=ROOT/'model'/'beach-datum.npy'
def reference():
 a=np.load(ROOT/'model'/'point_lobos.npz')
 v=a['v'];f=a['f']
 x,y,z=v.T
 keep=(x>-65.)&(x<-2.)&(y>-83.)&(y<-22.)&(z<6.)
 f=f[np.all(keep[f],axis=1)]
 print('faces',len(f))
 faces=v[f]
 ctr=faces.mean(axis=1)
 tree=cKDTree(ctr[:,:2])
 g=np.load(S/'grid.npz')
 xx,yy=np.meshgrid(g['x'],g['y'])
 grid=np.full(xx.shape,-11.,'f')
 flat=(xx>-63.)&(xx<-4.)&(yy>-78.)&(yy<-25.)
 pos=np.column_stack((xx[flat],yy[flat]))
 def calc(p):
  sd,q=tree.query(p,12)
  a,b,c=faces[q].transpose(2,0,1,3)
  da=a[:,:,:2]; db=b[:,:,:2]-da; dc=c[:,:,:2]-da
  rel=p[:,None,:]-da
  cross=lambda l,r:l[:,:,0]*r[:,:,1]-l[:,:,1]*r[:,:,0]
  det=cross(db,dc)
  valid=np.abs(det)>1e-7
  det[~valid]=1.
  u=cross(rel,dc)/det;w=cross(db,rel)/det
  valid&=(u>=-1e-5)&(w>=-1e-5)&(u+w<1.00001)
  z=a[:,:,2]*(1.-u-w)+u*b[:,:,2]+w*c[:,:,2]
  return np.where(valid,z,-11.).max(axis=1)
 grid[flat]=np.concatenate([calc(p) for p in np.array_split(pos,13)])
 np.save(OUT,grid)
 return grid
def assess(dat):
 g=np.load(S/'grid.npz')
 xx,yy=np.meshgrid(g['x'],g['y'])
 for i in [1,60,103,135]:
  a=np.load(S/('sea%+04d.npy'%i)).astype('f')
  h=a[:,:,0]-dat
  for zone in [(0.,.076),(.076,.26),(.26,.58)]:
   mask=(h>zone[0])&(h<=zone[1])&(dat>.43)&(yy<-30.)&(yy>-63.)&(xx>-55.)&(xx<-18.)
   if np.sum(mask):
    u=np.column_stack((xx[mask],yy[mask],a[mask]))
    print(i,zone,mask.sum(),np.round(np.median(u,axis=0),2),'p15,85',np.round(np.percentile(u[:,3],[15,85]),2))
if __name__=='__main__':assess(reference())
