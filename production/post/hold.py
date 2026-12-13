"""Test a bounded, motion-compensated *color correction* for fidgeting diffuse light.
Use the current exposure as the image. Confidence is deliberately low on moving
water, silhouettes, moving highlights, thin structural lines, or disocclusions.
The comparator is never substituted directly for a current exposure.
"""
from noise import *
def clock():return time.perf_counter()
def lum(y):return cv2.transform(y,np.array([[.2126,.7152,.0722]],np.float32))
def sq(a):return a*a
def grad(a):
 u=cv2.Sobel(a,cv2.CV_32F,1,0,ksize=3,scale=.125)
 v=cv2.Sobel(a,cv2.CV_32F,0,1,ksize=3,scale=.125)
 return sq(u)+sq(v)
def shrink(a,w):
 return cv2.resize(a,(w,int(a.shape[0]*w/a.shape[1]+.5)),interpolation=cv2.INTER_AREA)
def blur(a,sig):
 if sig==0:return a
 return cv2.GaussianBlur(a,(0,0),sig)
def smooth01(x):
 x=np.clip(x,0.,1.)
 return x*x*(3.-2.*x)
def fall(x,lo,hi):
 return smooth01((hi-x)/(hi-lo))
def rflow(guide,source,w,dx0):
 return flow(guide,source,w,2)
def compare(a,b,c, *,dim=1440,ratio=.456,limit=3.8,detail=.784,keep=False,show=False):
 # Input code values. Guide image for the flow is normalized.
 t0=clock()
 ya=lum(a);yb=lum(b);yc=lum(c)
 u=rflow(yb,ya,dim,None);v=rflow(yb,yc,dim,None)
 offset=sq(u+v);ofs=offset[:,:,0]+offset[:,:,1]
 d2=blur(ofs,1.4)
 conf=fall(d2,.168,1.45)
 prem=clock()
 # Envelope for small camera acceleration. Treat the projected color as a measurement of local diffuse light.
 l=warp(a,u);r=warp(c,v)
 l-=b;r-=b;l*=255.;r*=255.
 ref=(r+l)*.5
 # Clamp the correction where the geometry, the color, or occlusion changes abruptly.
 dl=lum(l);dr=lum(r)
 scale=yb*255.
 noise=1.-np.clip((scale-40.)/170.,0.,1.)
 # A small stroke across the diffuse tint is much less objectionable than a bright/dark edge switch.
 direct=(sq(l)+sq(r))*.5
 err=cv2.transform(direct,np.float32([[.295,.471,.234]]))
 guid=blur(err,.87)
 nearGradient=blur(grad(blur(scale,.72)),.887)
 # Require plausible neighbor motion, independently agreeing edges and sufficient texture consistency.
 confidence=conf*fall(guid+err*.176,8.,70.+noise*119.)*fall(nearGradient,5.78,226.)
 # Reject near specular water, identified by hue and luminance. Underwater set ratio to zero in the edit.
 hue=(b[...,1]-b[...,0])*255.
 water=fall(hue,8.,37.)*fall(255*(b[...,2]-b[...,0]),13.,58.)
 confidence*=.002+.998*water
 # Do not alter the high-contrast core. Only a narrow band of the residual frequencies, mostly color.
 z=limit*(.65+.35*noise)
 dev=ratio*ref
 bias=confidence[...,None]*dev
 # Low pass the correction in screen space to preserve the high-frequency texture of the current sample.
 smooth=blur(bias,detail)
 correction=.135*bias+.865*smooth
 correction*=fall(err,12.,124.)[...,None]*fall(nearGradient,15.,316.)[...,None]
 correction=np.clip(correction,-z[...,None],z[...,None])
 if show:
  lcor=lum(correction)
  print('analysis flow %.3f total %.3f'%(prem-t0,clock()-t0),'avg confidence',round(float(confidence.mean()),4),'new maximum per channel',round(float(abs(correction).max()),3))
  for name,s in [('all',np.ones_like(confidence,dtype=bool)),('high',confidence>.75),('dark',((yb<.26)&(conf>.5)&(guid<100.))),('edges',nearGradient>225.),('water',water<.05)]:
   if not s.any():continue
   dd=correction[s];y=lcor[s]
   print(name,'share %.2f%%'%(s.mean()*100.),'abs delta p50/95/99.9',np.percentile(abs(y),[50.,95.,99.9]).round(3),'RMS vs original %.4f %.4f'%(dd.std(),y.std()))
 target=np.clip(b+correction/255.,0.,1.)
 if keep:return target,confidence,correction,(u,v),conf
 return target
def stats(f,dir='F',dim=1440):
 a,b,c=[read16(f+i,dir) for i in (-1,0,1)]
 result,w,d,(u,v),co=compare(a,b,c,show=True,keep=True,dim=dim)
 out=ROOT/'previews';
 # Masks, effect at 12x and 42x on a native crop.
 mask=np.uint8(np.clip(shrink(w,1152)*255,0,255))
 cv2.imwrite(str(out/f'gate{f}.jpg'),mask)
 if f<180:x,y=2136,1082
 elif f>908:x,y=2100,1112
 else:x,y=1680,852
 def crop(a):return a[y:y+386,x:x+647]
 plate=np.vstack([np.hstack([crop(b),crop(result)]),np.hstack([crop(d)/255.*28.+.5,np.tile(crop(w)[:,:,None],(1,1,3))])])
 write(out/f'hold{f}.png',np.clip(plate,0.,1.))
def temporaltest(start=72,count=13,dim=1248):
 # Hold the optical flows fixed while measuring the native sequence and the corrected test.
 from collections import deque
 orig=deque(maxlen=3);variant=deque(maxlen=3);motion=deque(maxlen=3)
 def sy(y,uv,conf):
  a,b,c=y
  u,v=uv
  prev=warp(a,u);nxt=warp(c,v)
  diff=(b-.5*(prev+nxt))*255.
  band=blur(diff,.92)
  return np.asarray([r.std() for r in [diff[conf],band[conf],lum(band)[conf],lum(diff)[conf]]])
 records=[]
 for i in range(start-1,start+count+1):
  orig.append(read16(i))
  if len(orig)<3:continue
  z,w,d,uv,co=compare(*orig,keep=True,dim=dim)
  motion.append((uv,w>.62))
  variant.append((orig[1],z))
  if len(variant)<3:continue
  a,b=zip(*variant)
  s=sy(a,*motion[1]);t=sy(b,*motion[1])
  print('mid',i-2,'confidence',round(float(motion[1][1].mean()),3),'before',np.round(s,3),'after',np.round(t,3),flush=True)
  records.append([s,t])
 print('Average before & after',np.array(records).mean(0).round(4))
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser()
 p.add_argument('frames',type=int,nargs='+');p.add_argument('--dim',type=int,default=1408)
 p.add_argument('--run',type=int)
 args=p.parse_args()
 if args.run:temporaltest(args.frames[0],args.run,args.dim)
 else:
  for f in args.frames:stats(f,dim=args.dim)
