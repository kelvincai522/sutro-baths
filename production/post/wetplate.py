"""Light on a glass port. Modulation transfer at the edge of the lens, flare, warm scatter,
tone and an independent, reproducible exposure texture. No time-varying optical geometry."""
from sealook import *
from pathlib import Path
NAT=dict(bloom=1.755,vign=.455,cyan=.447,crisp=.048,sat=.027,ev=.459,micro=.078)
STOCK=dict(bloom=1.894,vign=.564,cyan=.33,crisp=.033,sat=-.089,ev=.63,micro=.042)
MILD=dict(bloom=1.605,vign=.479,cyan=.548,crisp=.063,sat=.044,ev=.504,micro=.119)
@functools.lru_cache(3)
def plate(h,w):
 f=w/3840.
 # A small fixed chromatic displacement peaking toward the corners of the port.
 u,v=np.meshgrid(np.arange(w,dtype='f'),np.arange(h,dtype='f'))
 x=(u-w*.509)/(w*.578);y=(v-h*.496)/(w*.578)
 r2=x*x+y*y
 return u,v,x*r2*f,y*r2*f,r2
def oblique(a,amt=.93):
 h,w=a.shape[:2]
 u,v,rx,ry,r2=plate(h,w)
 b=a.copy()
 for i,sign in [(0,.618),(2,-.652)]:
  q=sign*amt
  b[:,:,i]=cv2.remap(a[:,:,i],u-q*rx,v-q*ry,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
 # Recombine a limited amount of soft energy across the field with a higher share off axis.
 spread=cv2.GaussianBlur(b,(0,0),max(.47,.862*w/3840.))
 share=(.116+.276*r2)*amt
 b+=(spread-b)*share[:,:,None]
 return np.maximum(b,0.)
def carry(a,gain):
 # Warm rebound through a highlight. Use a smooth threshold in linear light.
 w=a.shape[1];h=a.shape[0];scale=w/3840.
 y=luma(a)
 # Isolate hot cores, including the window and its reflection in the water.
 hot=np.maximum(0.,y-1.236)
 z=np.minimum(hot,16.)*adapt(hot*.74)
 c=cv2.GaussianBlur(z,(0,0),max(.446,2.96*scale))
 d=resize(z,max(164,w//4))
 g=cv2.GaussianBlur(d,(0,0),13.21*scale*(d.shape[1]/w))
 glow=.701*c+.299*cv2.resize(g,(w,h),interpolation=cv2.INTER_LINEAR)
 # The halo fades through the source rather than veiling a whole area.
 influence=glow/(1.+.683*glow)*(.93-.92*adapt(y*.666))
 a+=(gain*influence)[:,:,None]*np.float32([.0237,.00865,.00421])
 return a
def optics(a,frame,version='N'):
 d=adapt((frame-437.)/18.)*adapt((538.-frame)/17.)
 gain={'J':.916,'N':1.,'T':1.21}[version]
 g=oblique(a,gain)
 g=carry(g,gain)
 # Gentle cross-sensitivity, strongest on the attenuated red channel under the surface.
 # Allow warm skin to coexist with the principally green-blue reflection in the water.
 imp=np.float32([[.977,.016,.004],[.003,1.008,.008],[.005,.026,1.008]])
 g=cv2.transform(g,imp)
 pref={'N':NAT,'T':STOCK,'J':MILD}[version]
 x=primary(g,depth=.979*d,**pref)
 # A gradual transition as the camera swings away from the wall of glass, exposing for skin.
 up=adapt((frame-742.)/139.)*adapt((1166.-frame)/136.)
 cross=adapt((frame-518.)/30.)*adapt((590.-frame)/27.)
 x*=2.**(.024-.095*up-.036*cross)
 return x,d
def transfer(g,d,version='N'):
 if version=='J':return printfilm(colored(g),film=.877,sat=.014,depth=d)
 x=colored(g)
 y=luma(x)
 dark=1.-adapt(y/.309)
 light=adapt((y-.674)/.326)
 # Local contrast and texture are controlled in scene light above. Preserve separation in the blacks.
 if version=='T':
  amount=.012+.022*dark-.018*light
  x+=amount[:,:,None]*np.float32([.924,.967,1.])
  x+=((x-y[:,:,None])*(.053-.06*dark)[:,:,None])
  return shoulder(toe(x,.0675,.014),.924,.991)
 x+=(.0158*dark-.011*light)[:,:,None]*np.float32([.912,.974,1.])
 x+=(x-y[:,:,None])*(.011-.119*dark-.042*light)[:,:,None]
 return shoulder(toe(x,.0581,.011),.947,.9984)
def grain(y,frame,amount=1.):
 # Broadly correlated emulsion, fine monochrome and coarser, lower-amplitude colour.
 rng=np.random.default_rng(2387371+int(frame)*3721)
 h,w=y.shape[:2]
 sz=w/3840
 u=luma(y)
 w1=np.sqrt(np.clip(u*(1.-u),0.,.25))
 a=(.00213+.00624*w1)*(.478+.53*adapt((1.-u)/.36))*(.647+.353*adapt(u/.061))
 dust=rng.standard_normal((h,w),dtype='f')
 if sz>.7:
  dust=.477*dust+1.232*cv2.GaussianBlur(dust,(0,0),.663*sz)
 broad=rng.standard_normal(((h+1)//2,(w+1)//2,3),dtype='f')
 ch=cv2.resize(broad,(w,h),interpolation=cv2.INTER_LINEAR)
 z=y+(dust[:,:,None]+.391*ch)*(a*amount*min(1.,sz**.72))[:,:,None]
 return np.clip(z,0.,1.)
def exposure(a,f,ver='N',texture=True):
 z,d=optics(a,f,ver)
 b=transfer(z,d,ver)
 if texture:b=grain(b,f,1.076)
 return b
def test(source,variants,w):
 path=Path(source);f=int(path.stem)
 x=read(path)
 if w!=3840:x=resize(x,w)
 out=ROOT/'previews'/'photometric'
 for v in variants:
  t=time.perf_counter()
  y=exposure(x,f,v) if v not in ('A','D','F') else process(x,f,v)
  print('%04d%s'%(f,v),y.shape,round(time.perf_counter()-t,2),y.mean((0,1)).round(4),np.percentile(y,[.3,50.,99.7]).round(4),flush=True)
  write(out/f'{f:04d}{v}.jpg',y,99)
if __name__=='__main__':
 import sys
 for x in sys.argv[3:]:test(x,sys.argv[2],int(sys.argv[1]))
