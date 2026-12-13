"""Scene-linear HDR rendering in an independent P3-D65, 1000 cd/m² view.
SMPTE ST 2084 on Rec.2020 primaries, via OCIO ACES 2.0."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from sealook import *
from itertools import chain
import json,sys,math
@functools.lru_cache(None)
def projector():
 c=ocio.Config.CreateFromBuiltinConfig('cg-config-v4.0.0_aces-v2.0_ocio-v2.5')
 return c.getProcessor('Linear Rec.709 (sRGB)','Rec.2100-PQ - Display','ACES 2.0 - HDR 1000 nits (P3 D65)',ocio.TRANSFORM_DIR_FORWARD).getDefaultCPUProcessor()

def mm(inxy,bxy=(.3127,.3290)):
 m=np.float64([[a,b,1.-a-b] for a,b in inxy]).T
 x,y=bxy
 return m*np.linalg.solve(m,np.float64([x, y, 1.-x-y])/y)
M709=mm([[.640,.330],[.300,.600],[.150,.060]])
MP3=mm([[.680,.320],[.265,.690],[.150,.060]])
M2020=mm([[.708,.292],[.170,.797],[.131,.046]])
t20s=np.float32(np.linalg.solve(M709,M2020));st20=np.float32(np.linalg.solve(M2020,M709));t20p=np.float32(np.linalg.solve(MP3,M2020))
def ly(p):return cv2.transform(p,np.float32(M2020[1:2]))
def display(p):return cv2.transform(p,t20s)
def inverse_display(p):return cv2.transform(p,st20)
def p3(p):return cv2.transform(p,t20p)
m1=2610./16384.;m2=2523./32.;c1=3424./4096.;c2=2413./128.;c3=2392./128.
def linear(p):
 a=p**(1./m2)
 return 1e4*(np.maximum(a-c1,0.)/(c2-c3*a))**(1./m1)
def pq(z):
 f=(z*.0001)**m1
 return ((c1+c2*f)/(1.+c3*f))**m2
def lens(x,f):
 depth=adapt((f-437.)/18.)*adapt((538.-f)/17.)
 from wetplate import optics
 return (2.**.24)*optics(x,f,'T')[0]
def develop(z,key):
 if key=='A':v=z*1.79
 else:
  y=luma(z)
  gain=1.11+.783*y/(.086+y)
  if key=='B':
   gain=1.245+.723*(y*y)/(.015+y*y)
  if key=='C':
   gain=1.19+.702*(y*y)/(.011+y*y)
  if key=='D':
   gain=1.22+.75*(y*y)/(.00791+y*y)
  cube=y[...,None]
  # Small shadow tint adjustment and saturation.
  sat=1.
  if key=='C':sat=.91
  if key=='D':sat=.965
  if key in ('E','F','G','H'):
   # Midtone richness. Red and turquoise are limited independently against the
   # remaining distance to the gamut boundary in scene light.
   water=adapt((z[...,1]-z[...,0])/(y+.0024)*1.3)
   dark=1.-adapt((y-.21)/.43)
   gain=1.177+.779*y*y/(.00993+y*y)
   if key=='E':
    boost=.087+.024*water
   elif key=='F':
    boost=.139+.063*water
   elif key=='G':
    boost=.159+.129*water
   else:
    boost=.123+.128*water
    gain=1.194+.771*y*y/(.00781+y*y)
   headroom=np.min(z,axis=2)/(y+1e-5)
   lim=np.maximum(0.,headroom)*.89
   boost*=.513+.487*dark
   q=np.minimum(1.,lim/np.maximum(boost,.001))
   boost*=q*(1.+q-q*q)
   sat=1.+boost[...,None]
  v=np.maximum((z-cube)*sat+cube,0.)*gain[...,None]
 chw=np.ascontiguousarray(v,dtype=np.float32)
 projector().applyRGB(chw)
 return chw
def screen(p,ratio=1.,effective=203.,knee=.36,peak=1.):
 # A monitor simulation for checking the look on a 709 display.
 r=display(p)*(ratio/effective)
 raw=np.maximum(r.max(axis=2),1.e-12)
 v=np.maximum(0.,raw-knee)
 above=knee+(1.-np.exp(-v/(peak-knee)))*(peak-knee)
 r*=np.minimum(1.,above/raw)[...,None]
 return np.clip(r,0.,1.)**(1./2.4)
def strip(key,f,x,w=960):
 folder=ROOT/'previews'/'arclight'
 z=lens(x,f)
 sd=printfilm(colored(z,exp=0.))
 p0=inverse_display((sd**2.4)*203.)
 y0=ly(p0)
 write(folder/f'{f:04d}S.jpg',sd,q=97)
 write(folder/f'{f:04d}T.jpg',screen(p0),q=97)
 print(f,'S',np.percentile(y0,[5,50,95,99,100]).round(2),f'Yavg {y0.mean():.3f}',flush=True)
 for k in key:
  st=time.perf_counter()
  q=develop(z,k)
  dt=time.perf_counter()-st
  p=linear(q)
  y=ly(p)
  pic=screen(p)
  write(folder/f'{f:04d}{k}.jpg',pic,q=97)
  write(folder/f'{f:04d}{k}dim.jpg',screen(p,effective=1000.,knee=.89),q=96)
  # Evaluate relative display light in luminous areas and in shadows.
  pp=p3(p)
  dark= y0<40.
  bg=dark & (y0>2.)
  diff=np.mean((pic[bg]-screen(p0)[bg]),axis=0)
  print(f,k,np.percentile(y,[5,50,95,99,100]).round(2),f'avg {y.mean():.2f}, avg.MaxRGB {p.max(2).mean():.2f}, Max {p.max():.1f}, P3 range {pp.min():.3f}–{pp.max():.1f}, ODT {dt:.2f}',np.round(255*diff,1),flush=True)
 return True
def tests():
 keys=sys.argv[1];w=int(sys.argv[2])
 for v in sys.argv[3:]:
  f=int(v);raw=read(ROOT/'frames'/'speed'/f'{f:04d}.exr')
  if w!=3840:raw=resize(raw,w)
  strip(keys,f,raw,w)
if __name__=='__main__':tests()
