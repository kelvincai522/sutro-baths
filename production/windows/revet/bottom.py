"""An inner cell at the toe of the riprap. All horizontal axes follow the survey."""
from locate import *
import basin
from basin import raster,curve,read,gx,gy,zm,cv2,dx,aligned,x,y,G,B,water
from pathlib import Path
import time
D=Path(__file__).resolve().parent
xx,ix=aligned(x,-70.31,209)
yy,iy=aligned(y,-40.34,102)
C=len(xx);R=len(yy)
X,Y=np.meshgrid(xx,yy)
s=np.load(S/'plates'/'shell.npz')
ixb,iyb=int(s['ix']),int(s['iy'])
fine=np.s_[0:3*(iyb+200-iy)+1,3*(ixb-ix):]
adj=np.s_[3*(iy-iyb):,:3*(ix+209-ixb)+1]
assert ix<ixb<ix+209<ixb+168 and iyb<iy<iyb+200<iy+102
assert np.allclose(X[fine],s['p'][:,0].reshape(601,505)[adj])
assert np.allclose(Y[fine],s['p'][:,1].reshape(601,505)[adj])
J,I=np.mgrid[:R,:C].astype('f')
def interpolate(x0,y0,step):
 u=(X-x0)/step;v=(Y-y0)/step
 i=np.int32(u);j=np.int32(v)
 a=np.float32(u-i);b=np.float32(v-j)
 i0,j0=int(i.min()),int(j.min())
 roi=np.s_[j0:int(j.max())+2,i0:int(i.max())+2]
 i-=i0;j-=j0
 def read(data):
  q=np.ascontiguousarray(data[roi],dtype='f')
  p,r=(a,b) if q.ndim==2 else (a[:,:,None],b[:,:,None])
  return (q[j,i]*(1.-p)+q[j,i+1]*p)*(1.-r)+(q[j+1,i]*(1.-p)+q[j+1,i+1]*p)*r
 return read
# Explicit node indexing avoids sub-ulp drift at the last boundary.
ri=np.minimum(J//3,101).astype('i');ci=np.minimum(I//3,208).astype('i')
a=I/3.-ci;b=J/3.-ri
def matched(fin):
 q=np.ascontiguousarray(fin[iy:iy+103,ix:ix+210],dtype='f')
 p,r=(a,b) if q.ndim==2 else (a[:,:,None],b[:,:,None])
 return np.float32((q[ri,ci]*(1.-p)+q[ri,ci+1]*p)*(1.-r)+(q[ri+1,ci]*(1.-p)+q[ri+1,ci+1]*p)*r)
def linked(f):
 r=matched(water(max(-2,min(f,290))))
 r[fine]=np.load(W/'draught'/'field'/('water%+04d.npy'%max(-2,min(f,290))),mmap_mode='r')[adj]
 return r
def circ():
 ux=(X-gx[0])/(gx[1]-gx[0])
 vy=(Y-gy[0])/(gy[1]-gy[0])
 i,j=int(ux.min())-3,int(vy.min())-3
 hi,to=int(ux.max())+4,int(vy.max())+4
 domain=(slice(j,to),slice(i,hi))
 maps=cv2.convertMaps(np.float32(ux-i),np.float32(vy-j),cv2.CV_16SC2)
 def resample(z):return cv2.remap(z,*maps,cv2.INTER_LINEAR)
 return domain,resample
def data():
 F=np.load(D/'bottom.npz')
 return [F[k] for k in ('bed','raw','terrain','blocks','cover','edge','off')]
def prepare():
 roi,step=circ();off=step(zm[roi].astype('f'))
 terrain=np.full((R,C),-32.,'f')
 t=np.load(G/'point_lobos.npz')
 print('Terrain',raster(terrain,t['v'],t['f'],xx[0],yy[0],dx),flush=True)
 t=np.load(G/'flag_rock.npz')
 print('Headland',raster(terrain,t['v'],t['f'],xx[0],yy[0],dx),flush=True)
 terrain=np.where(terrain>-27.,terrain,off)
 t=np.load(D/'full.npz')
 wall=np.full((R*3,C*3),-32.,'f')
 print('Stones',raster(wall,t['v'],t['f'],xx[0]-dx/3.,yy[0]-dx/3.,dx/3.),flush=True)
 t=np.load(D/'fresh.npz')
 print('New bed',raster(wall,t['v'],t['f'],xx[0]-dx/3.,yy[0]-dx/3.,dx/3.),flush=True)
 rock=np.moveaxis(wall.reshape(R,3,C,3),1,2).reshape(R,C,9)
 more=np.maximum(0.,rock-terrain[:,:,None])
 cover=(more>.006).mean(2).astype('f')
 blocks=.491*more.mean(2)+.262*more.max(2)+.247*np.median(more,axis=2)
 raw=terrain+blocks
 edge=np.minimum.reduce((X-xx[0],xx[-1]-X,Y-yy[0],yy[-1]-Y))
 bed=terrain+np.minimum(2.317,blocks)
 bed=off+curve(edge,.04,1.74)*(bed-off)
 np.savez(D/'bottom.npz',bed=bed,raw=raw,terrain=terrain,blocks=blocks,cover=cover,edge=edge,off=off)
 print('Dims',C,R,xx[[0,-1]],yy[[0,-1]],ix,iy,'z',bed.min(),bed.max(),flush=True)
 print('X, y at +0.5m datum, boulders, bare ground and legacy water and depth at 0.95m south of wrack')
 surface=linked(103)
 for q in np.arange(-68,-31,.95):
  i=np.searchsorted(xx,q)
  active=np.flatnonzero((bed[:,i]>.5)&(yy>-35.71))
  if not len(active):continue
  j=active[0];k=max(0,j-15)
  area=surface[k,i]
  print(round(q,2), round(yy[j],2),np.round([blocks[j,i],terrain[j,i],off[j,i],area[0],area[1],area[0]-bed[k,i]],2))
if __name__=='__main__':prepare()
