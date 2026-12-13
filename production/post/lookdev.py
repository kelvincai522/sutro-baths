"""Photographic finishing test. Work in linear Rec.709 primaries until the display rendering transform."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from colorio import *
import sys
cv2.setNumThreads(1)
def luma(img):
 return cv2.transform(img,np.array([[.2126,.7152,.0722]],np.float32))
def resize(img,w):
 h,w0=img.shape[:2]
 return cv2.resize(img,(w,round(h*w/w0)),interpolation=cv2.INTER_AREA if w0>w else cv2.INTER_CUBIC)
def scatter(rgb,amt=1.,scale=1.):
 # An energy-preserving core with long scatter tails. The warm emulsion has a slightly larger spread in red.
 h,w=rgb.shape[:2]
 hw=(w,h)
 f=scale*w/3840
 lum=luma(rgb)
 z=rgb*np.minimum(1.,18./np.maximum(lum,1.e-6))[:,:,None]
 blur=[(.0117,4.),(.0123,13.),(.0109,42.),(.0094,142.),(.0048,342.)]
 glow=None
 tmp=resize(z,max(256,w//2));n=tmp.shape[1]
 for level,radius in blur:
  goal=min(n,max(36,int(w*2.99/(radius*f))))
  if goal<n*.866:
   tmp=resize(tmp,goal);n=goal
  q=cv2.GaussianBlur(tmp,(0,0),radius*f*(n/w),borderType=cv2.BORDER_REPLICATE)
  sz=(max(512,w//3),max(288,h//3))
  q=cv2.resize(q,sz,interpolation=cv2.INTER_CUBIC)
  if glow is None:glow=q*level
  else:glow+=q*level
 glow=cv2.resize(glow,hw,interpolation=cv2.INTER_CUBIC)
 lam=np.float32([1.133,.965,.984])*amt
 return (1.-sum(a for a,b in blur)*lam)*rgb+glow*lam
def adapt(v,x=1):
 y=np.clip(v,0,1)
 return (y*y*(3-2*y))**x
@functools.lru_cache(8)
def field(h,w):
 xx=(np.arange(w,dtype='f')+.5-w/2)/(w/2)
 yy=(np.arange(h,dtype='f')+.5-h*.495)/(h*.5)
 return np.sqrt((xx[None,:]**2+.69*yy[:,None]**2)/1.69)
def before(a,bloom=1.,vign=.394,cyan=.62,crisp=.055,sat=.076,ev=.31,micro=.093,under=False):
 h,w=a.shape[:2]
 f=w/3840
 x=scatter(a,amt=bloom) if bloom else a.copy()
 # Lens shading, broad highlights and a trace of cooler bounce in the blacks.
 radius=field(h,w)
 lum=luma(x)
 k=1./(1.+lum*10.)
 x[:,:,0]*=1.+cyan*(.047-.147*k)
 x[:,:,1]*=1.+cyan*(.002+.018*k)
 x[:,:,2]*=1.+cyan*(-.044+.101*k)
 lum=luma(x)
 grey=lum[:,:,None]
 x+=(x-grey)*sat
 # Modest separation of the subjects from the glass roof. No metering changes between frames.
 powers=ev-.24-vign*radius**2.066
 if crisp:
  ld=np.log2(.0171+lum)
  down=resize(ld,min(516,w))
  medium=cv2.resize(cv2.GaussianBlur(down,(0,0),9.81),(w,h),interpolation=cv2.INTER_CUBIC)
  detail=cv2.GaussianBlur(ld,(0,0),max(1.38,4*f))-medium
  powers+=crisp*np.tanh(detail*1.24)
 x*=np.exp2(powers)[:,:,None]
 # Local acutance on the luminance channel only
 if micro:
  z=np.log2(lum+.0121)
  d=z-cv2.GaussianBlur(z,(0,0),1.44*f+.11)
  x*=np.exp2(np.clip(d,-.68,.68)*micro)[:,:,None]
 return np.maximum(x,0.)
def after(y,film=1.,sat=.028,under=False):
 # Fine control over the shoulder and flare. Preserve the colour of the highlights on skin.
 v=luma(y)
 l=v[:,:,None]
 shadows=.0049*(1.-adapt(v/.23))
 y+=shadows[:,:,None]
 y+=(sat*(1.-adapt(v/.93))[:,:,None])*(y-l)
 y-=film*(.0155*np.sin(np.pi*2.03*v)*np.maximum(0,np.sin(v*np.pi))**1.12)[:,:,None]
 return y
def tests(src,w=1200):
 file=Path(src)
 f=int(file.stem)
 arr=read(file)
 if w<3840:arr=resize(arr,w)
 t=time.perf_counter()
 dest=ROOT/'previews'/'looks'
 for code,im in [('A',colored(arr)),('B',after(colored(before(arr)))),('C',after(colored(before(arr,bloom=1.8,vign=.537,cyan=.894,crisp=.096,sat=.148,ev=.412,micro=.164)),film=1.43,sat=.056))]:
  write(dest/('%04d%s.jpg'%(f,code)),im,q=98)
  print(code,f,im.shape,im.mean(axis=(0,1)).round(4),np.percentile(im[::10],[.01,.1,2,99.9,99.99]).round(3),'clipped',round(100*(np.sum(im<0)+np.sum(im>1))/im.size,5),flush=True)
 print(f,time.perf_counter()-t,flush=True)
if __name__=='__main__':
 for s in sys.argv[2:]:tests(s,int(sys.argv[1]))
