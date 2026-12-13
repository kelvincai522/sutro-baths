"""Align two optical centers in each Library of Congress card.

Only scan rotation, tiny scale differences, margin cuts and vertical curl are
adjusted here. Horizontal disparity information comes from the photos themselves.
"""
import os, json, sys, cv2, math
import numpy as np
from PIL import Image,ImageDraw
from pathlib import Path
cv2.setNumThreads(2)
HERE=Path(__file__).resolve().parent
WORK=HERE/'align'; WORK.mkdir(exist_ok=True)
# Observed windows in the 512x275 proof. x left, x right, y, central width and height.
windows={
 33:(51,254,59,194,176),34:(48,254,59,198,174),35:(52,256,57,198,178),
 36:(52,255,58,195,175),37:(55,258,26,197,211),38:(49,255,64,199,170),
 39:(49,254,60,196,174),40:(50,256,62,194,171),41:(48,258,60,202,176),
 42:(64,261,62,191,175),43:(49,255,58,199,179),44:(55,257,83,194,161),
 45:(57,257,77,195,160)
}
def name(n):return f'1s107{n:02}'
def imread(n):
 im=Image.open(HERE/'originals'/(name(n)+'.tif'))
 assert im.size==(6005,3222)
 return im
def halves(n):
 a=np.asarray(imread(n))
 x1,x2,y,w,h=[round(j*6005/512) for j in windows[n]]
 return a[y:y+h,x1:x1+w],a[y:y+h,x2:x2+w]
def mono(a):return cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
def measurements(n,refresh=False):
 path=WORK/f'{n}-points.npz'
 if path.exists() and not refresh:
  data=np.load(path)
  return data['xy'],data['uv'],data['size']
 l,r=halves(n); height,width=l.shape[:2]
 # original matches plus contrast-equalized half scale
 core=[[],[]]
 for k,mm in [(1.,4000),(.57,2200)]:
  sift=cv2.SIFT_create(nfeatures=mm,contrastThreshold=.013,edgeThreshold=11)
  e,d=[],[]
  for im in [l,r]:
   a=mono(im)
   if k<1.:
    a=cv2.resize(a,(0,0),fx=k,fy=k,interpolation=cv2.INTER_AREA)
    a=cv2.createCLAHE(clipLimit=1.8,tileGridSize=(12,12)).apply(a)
   ix,ds=sift.detectAndCompute(a,None)
   e.append(np.float64([t.pt for t in ix])/k)
   d.append(np.float32(np.sqrt(ds/(ds.sum(1,keepdims=True)+1e-5))))
  ns=[]
  for j in range(2):
   hits=cv2.BFMatcher().knnMatch(d[j],d[1-j],k=2)
   ns.append({a.queryIdx:a.trainIdx for a,b in hits if a.distance<=.77*b.distance})
  keep=np.array([(i,j) for i,j in ns[0].items() if ns[1].get(j,-1)==i])
  for j in range(2):core[j].append(e[j][keep[:,j]])
 xy,uv=map(np.vstack,core)
 mask=(np.max(np.abs(xy-uv),axis=1)<width*.25)
 xy=xy[mask];uv=uv[mask]
 size=np.array([width,height])
 np.savez(path,xy=xy,uv=uv,size=size)
 return xy,uv,size
def polyfit(uv,err,weight,size,degree=1):
 x,y=((uv-size/2)/size[0]).T
 basis=[x,y,np.ones(len(x))] if degree==1 else [x,y,np.ones(len(x)),x*x,x*y,y*y]
 coefs=np.linalg.lstsq(np.stack(basis).T*weight[:,None],err*weight,rcond=None)[0]
 return coefs,err-coefs@np.stack(basis)
def solve(n,refresh=False):
 xy,uv,size=measurements(n,refresh)
 error=xy[:,1]-uv[:,1]
 margin=xy[:,0]-uv[:,0]
 mask=(np.abs(error-np.median(error))<40)&(np.abs(margin-np.median(margin))<150)
 wt=np.float64(mask)
 for degree in [1,2]:
  for j in range(8):
   co,err=polyfit(uv,error,wt,size,degree)
   mad=1.4826*np.median(np.abs(err[mask]))
   wt=np.where(mask,np.maximum(0,1-(err/(max(.85,mad)*3.6))**2),0)
  if degree==1:linear=co;first=mad
 # The horizontal transform is the rigid part implied by the fit for vertical.
 slope,scale,oy=linear
 a,b=((uv-size/2)/size[0]).T
 dx=margin-(scale*a-slope*b)
 ok=(np.abs(err)<max(mad*3.4,1.6))&mask
 dt=dx[ok]; yy=xy[ok,1]
 lim=np.percentile(dt,[2,10,50,90,98])
 near,far=np.median(dt[yy>size[1]*.65]),np.median(dt[yy<size[1]*.33])
 print('Card %d   %4d/%4d  %.2f → %.2f  X %.3f  scale %.3f  rot %.3f  d' %(n,ok.sum(),len(ok),first,mad,100/size[0],1+scale/size[0],np.degrees(slope/size[0])),np.round(lim,1),'lower−upper %.1f' %(near-far),flush=True)
 quant=(lim[1]+lim[3])*.12+.76*lim[2]
 return dict(n=n,size=size.tolist(),center=quant,linear=linear.tolist(),vert=co.tolist(),npoints=int(ok.sum()),rms_v=mad,dx=lim.tolist(),bias=near-far,top=far,bottom=near)
if __name__=='__main__':
 rr=[solve(n,'fresh' in sys.argv) for n in windows]
 (WORK/'solutions.json').write_text(json.dumps(rr,indent=1))
