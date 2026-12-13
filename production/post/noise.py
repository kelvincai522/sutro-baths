"""Estimate flicker at the static parts of the hall with motion compensation for QC only."""
from grade import *
import time,sys
from dataclasses import dataclass
cv2.setNumThreads(2)
def low(y,w):
 return np.uint8(np.clip(resize(y,w)*255+.5,0.,255.))
def flow(j,adj,w=1536,quality=2):
 t0=time.perf_counter()
 s=j.shape[1]/w
 dis=cv2.DISOpticalFlow_create(quality)
 if quality==2:
  dis.setPatchStride(3);dis.setFinestScale(0);dis.setVariationalRefinementIterations(6)
 dx=dis.calc(low(j,w),low(adj,w),None)
 q=cv2.resize(dx,(j.shape[1],j.shape[0]),interpolation=cv2.INTER_CUBIC)*s
 return q
def warp(a,v):
 h,w=a.shape[:2]
 t=np.copy(v);t[:,:,0]+=np.arange(w,dtype='f')[None];t[:,:,1]+=np.arange(h,dtype='f')[:,None]
 return cv2.remap(a,t,None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def stats(f,a,b,c,w=1536):
 t0=time.perf_counter()
 x=luma(b)
 u=flow(x,luma(a),w);v=flow(x,luma(c),w)
 dif=np.linalg.norm(u+v,axis=2)
 print('Motion time %.3f'%(time.perf_counter()-t0))
 g=cv2.GaussianBlur(x,(0,0),1.2)
 lap=cv2.Laplacian(g,cv2.CV_32F)
 xx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3)/8.
 yy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)/8.
 edge=np.hypot(xx,yy)
 prev=warp(a,u);post=warp(c,v)
 z=(x-.5*luma(prev+post))*255.
 print('Motion med',np.percentile(np.linalg.norm(u[::8],axis=-1),[1,25,50,75,99]).round(3),'error',np.percentile(dif[::8],[5,50,95]).round(3))
 print('flat | size | residual luma median p95 p99 | residual energy / 8-bit | blue')
 for limit in [.002,.005,.01,.02,.05,.08,.5,500]:
  mask=(edge<limit)&(dif<.826)&(abs(lap)<.017)
  if limit==500:mask[:]=1
  dd=(b-.5*(prev+post))*255.
  dv=dd[mask];dy=z[mask]
  print('%7.3f  %5.2f'%(limit,100*mask.mean()),np.percentile(abs(dy),[50,95,99]).round(3),np.std(dy).round(3),np.percentile(abs(dv[:,2]),[50,95]).round(3))
 cv2.imwrite(str(ROOT/'previews'/'drift.jpg'),np.uint8(resize(np.clip(9.*abs(z),0.,255.),1536)))
if __name__=='__main__':
 f=int(sys.argv[1]) if sys.argv[1:] else 4
 stats(f,*[read16(i) for i in range(f-1,f+2)],w=int(sys.argv[2]) if sys.argv[2:] else 1536)
