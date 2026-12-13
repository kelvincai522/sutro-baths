"""Compare the unaltered motion and residual filter with independent, high-sample focus renders."""
from hold import *
import json,sys
def checkref(f=76,tag='F',dim=1536):
 refdir=ROOT/'frames'/'reference'
 conf=list(sorted(refdir.glob('%04d*.json'%f)))[-1]
 e=json.loads(conf.read_text())
 x1,x2,y1,y2=e['x1'],e['x2'],e['y1'],e['y2']
 rgb=read(conf.with_suffix('.exr'));print('Reference',rgb.shape, 'goal',(y2-y1,x2-x1))
 head=OpenEXR.File(str(conf.with_suffix('.exr')),header_only=True).header()
 for k in ['dataWindow','displayWindow','Frame','cycles.ViewLayer.samples']: print(k,head.get(k))
 src=read(ROOT/'frames'/'UHD'/('%04d.exr'%f))
 # Check crop alignment.
 lref=luma(rgb);lbase=luma(src)
 h,w=lref.shape
 best=[9.]
 for dx in range(-2,3):
  for dy in range(-2,3):
   crop=lbase[y1+dy:y1+dy+h,x1+dx:x1+dx+w]
   err=float(abs(crop[::2]-lref[::2]).mean())
   if err<best[0]:best=[err,dx,dy]
 print('Aligned',best)
 _,dx,dy=best
 x1+=dx;y1+=dy;src[y1:y1+h,x1:x1+w]=rgb
 piece=(slice(y1+32,y1+h-32),slice(x1+32,x1+w-32))
 truth=process(src,f,'F')[piece].copy()
 del src
 tri=[read16(fi,tag) for fi in (f-1,f,f+1)]
 now=tri[1][piece].copy()
 res,m,delta,_,co=compare(*tri,keep=True,dim=dim)
 crop=res[piece];mask=m[piece];d=delta[piece]
 before=(now-truth)*255.;after=(crop-truth)*255.
 ed=grad(blur(lum(now)*255,.8))
 print('name/count/motion energy before → after/8 bit mean absolute error / optimum times strength')
 def summary(test):
  for name,g in [('total',np.ones_like(mask,bool)),('flat',ed<2.),('tones',(ed<36.)&(ed>2.)),('contrast',ed>36.),('edges',ed>441.),('masked',mask<.046),('applied',mask>.7),('medium',(mask>.1)&(mask<.7)),('dark',(lum(now)<.22)&(ed<22)),('yellow',(now[:,:,0]>.55)&(now[:,:,0]<.78)&(ed<18.)),('clip',np.max(np.abs(d),2)>2.)]:
   print('%-11s %6d'%(name,g.sum()),end='  ')
   if g.sum()<64:print('');continue
   a,b,c=[test(q)[g] for q in (before,after,d)]
   ko=-(a*c).sum()/np.maximum(1.e-8,(c*c).sum())
   print('%.3f → %.3f     %.3f → %.3f     gain %.2f'%(np.sqrt(np.mean(sq(a))),np.sqrt(np.mean(sq(b))),abs(a).mean(),abs(b).mean(),ko))
 summary(lambda v:v)
 summary(lambda v:blur(v,1.25))
 # Frame, filter and target crops plus difference maps
 def sub(a):return a[274:568,332:807]
 error=.5+np.concatenate([sub(before),sub(after),sub(d)],axis=1)*10./255.
 q=np.concatenate([np.concatenate([sub(a) for a in [now,crop,truth]],axis=1),np.clip(error,0.,1.)],axis=0)
 write(ROOT/'previews'/('refcheck%04d.png'%f),q)
if __name__=='__main__':checkref(int(sys.argv[1]))
