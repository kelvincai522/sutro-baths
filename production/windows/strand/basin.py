"""Embed the settled stones and terrain into the fine-grid cove simulation."""
from chart import *
from measure import read,zm,gx,gy
from numba import njit
import cv2
cv2.setNumThreads(1)
S=Path(__file__).resolve().parent
def aligned(v,v0,n):
 i=int(np.searchsorted(v,v0))
 active=v[i:i+n+1]
 fine=np.interp(np.arange(0,n*3+1)/3,np.arange(n+1),active)
 assert np.allclose(np.diff(fine),.18975/3,atol=6e-6)
 return fine.astype('f'),i
xx,ix=aligned(x,-52.57,168);yy,iy=aligned(y,-66.06,200)
W=len(xx);H=len(yy)
X,Y=np.meshgrid(xx,yy)
dx=.18975/3.
def smooth(t):
 a=np.clip(t,0.,1.);return a*a*(3.-2.*a)
def curve(t,a,b):return smooth((t-a)/(b-a))
@njit(cache=True)
def raster(z,p,triangles,x0,y0,ds):
 h,w=z.shape
 num=0
 for j in range(len(triangles)):
  a,b,c=triangles[j]
  x1=(p[a,0]-x0)/ds;y1=(p[a,1]-y0)/ds;z1=p[a,2]
  x2=(p[b,0]-x0)/ds;y2=(p[b,1]-y0)/ds;z2=p[b,2]
  x3=(p[c,0]-x0)/ds;y3=(p[c,1]-y0)/ds;z3=p[c,2]
  lo=max(int(np.ceil(min(x1,x2,x3)-.0005)),0)
  hi=min(int(np.floor(max(x1,x2,x3)+.0005)),w-1)
  bo=max(int(np.ceil(min(y1,y2,y3)-.0005)),0)
  to=min(int(np.floor(max(y1,y2,y3)+.0005)),h-1)
  if hi<lo or to<bo:continue
  u=x2-x1;v=y2-y1;r=x3-x1;t=y3-y1
  det=u*t-v*r
  if abs(det)<1.e-9:continue
  for i in range(bo,to+1):
   for k in range(lo,hi+1):
    s=((k-x1)*t-(i-y1)*r)/det
    q=((i-y1)*u-(k-x1)*v)/det
    if s>=-.0003 and q>=-.0003 and s+q<=1.0003:
     z[i,k]=max(z[i,k],z1*(1.-s-q)+s*z2+q*z3);num+=1
 return num
def circ():
 ux=(X-gx[0])/(gx[1]-gx[0])
 vy=(Y-gy[0])/(gy[1]-gy[0])
 i,j=int(ux.min())-3,int(vy.min())-3
 hi,to=int(ux.max())+4,int(vy.max())+4
 domain=(slice(j,to),slice(i,hi))
 maps=cv2.convertMaps(np.float32(ux-i),np.float32(vy-j),cv2.CV_16SC2)
 def resample(z):return cv2.remap(z,*maps,cv2.INTER_LINEAR)
 return domain,resample
def prepare():
 domain,resample=circ()
 coarse=resample(zm[domain].astype('f'))
 datum=np.full((H,W),-11.,'f')
 t=np.load(G/'point_lobos.npz')
 print('Terrain',raster(datum,t['v'],t['f'],xx[0],yy[0],dx))
 valid=(datum>-10.)
 soil=np.where(valid,datum,coarse)
 t=np.load(S/'chips.npz')
 # One horizontal subcell per centimetre or two. A narrow gravel
 # channel remains permeable when just a corner crosses a cell.
 fine=np.full((H*3,W*3),-11.,'f')
 print('Stones',raster(fine,t['v'],t['f'],xx[0]-dx/3.,yy[0]-dx/3.,dx/3.))
 rock=np.moveaxis(fine.reshape(H,3,W,3),1,2).reshape(H,W,9)
 height=np.maximum(0.,rock-soil[:,:,None])
 cover=(height>.003).mean(2).astype('f')
 bump=.52*height.mean(2)+.35*height.max(2)+.13*np.median(height,axis=2)
 # The measured top of a large boulder blocks water. Its true top
 # remains a solid, outside the connected free surface.
 bed=soil+np.minimum(1.47,bump)
 edge=np.minimum.reduce((X-xx[0],xx[-1]-X,Y-yy[0],yy[-1]-Y))
 ratio=curve(edge,.04,1.96)
 bed=coarse+ratio*(bed-coarse)
 print('m',xx[[0,-1]],yy[[0,-1]],ix,iy,W,H,'soil',soil.min(),soil.max(),'pebble cells',np.sum(bump>.01))
 np.savez(S/'bank.npz',soil=soil,bed=np.float32(bed),bump=bump,bound=coarse,edge=edge,cover=cover,datum=datum)
if __name__=='__main__':prepare()
