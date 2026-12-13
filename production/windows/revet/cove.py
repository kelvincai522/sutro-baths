"""Resolve flow at the rock faces in a nested grid with the measured offshore forcing."""
from basic import *
import ctypes as ct
t0=time.monotonic()
key=sys.argv[1]
out=D/'store'/key
out.mkdir(exist_ok=True,parents=True)
A=float(sys.argv[2]) if len(sys.argv)>2 else .162
START=-73
STOP=290
SCALES=(.057,.251,.381)
# The low frequency sea on the south and old moving shoal on the east
# are prescribed far away from the boulder groups. No forcing at impact.
openwater=curve(Y,-32.19,-35.72)*curve(X,-66.,-60.)
coast=curve(Y,-24.,-21.88)
seam=curve(edge,2.7,.15)
groin=curve(X,-51.72,-45.)*curve(Y,-30.25,-33.81)
rate=np.maximum(23.17*seam,12.85*np.maximum(coast,groin))
rate=np.float32(np.maximum(rate,7.2*openwater))
def wave(f):
 q=context(f)
 # Oblique short waves unresolved in the outer grid. The dominant
 # wavelength carries its own depth-dependent phase velocity here.
 wave=np.zeros_like(X);ux=np.zeros_like(X);vy=np.zeros_like(X)
 for theta,c,x0,y0,frame,coef,sd,duration in ((.334,3.64,-56.73,-34.71,47.,1.,5.7,.183),
      (.515,3.82,-57.13,-34.90,59.,.65,3.81,.218),(-.543,3.13,-50.11,-34.64,38.,.684,4.09,.168),
      (-.117,3.426,-54.92,-34.82,-27.,.716,6.02,.273),(.612,3.21,-55.91,-35.1,99.,.926,4.61,.242),
      (.061,3.406,-58.41,-35.61,178.,1.02,7.42,.321)):
  dx=X-x0;dy=Y-y0
  tx,ty=sin(theta),cos(theta)
  along=tx*dx+ty*dy
  cross=ty*dx-tx*dy
  time0=(f-frame)/24.-along/c+.071*np.sin(1.355*cross+theta*7.98)+.023*np.cos(2.13*cross+.0871*frame)
  form=np.exp(-(time0/duration)**2)-.361*np.exp(-((time0+.466)/(.315+duration))**2)
  rise=A*coef*form*np.exp(-(cross/sd)**4)*curve(q[0],.115,.535)*openwater
  wave+=rise;ux+=tx*rise;vy+=ty*rise
 dh=2.*np.sqrt(9.80665)/(np.sqrt(np.maximum(.037,q[0]+wave))+np.sqrt(np.maximum(.037,q[0])))
 q[0]=np.maximum(0.,q[0]+wave);q[1]+=ux*dh;q[2]+=vy*dh
 return q
lib=ct.CDLL(str(D/'inwash.so'))
buf=np.ctypeslib.ndpointer(np.float32,flags='C_CONTIGUOUS')
lib.begin.argtypes=[buf]*4;lib.begin.restype=None
lib.step.argtypes=[buf]*2;lib.step.restype=None
assert z.shape==(307,628)
q=wave(START)
lib.begin(z,cover,rate,q)
np.save(out/('current%+04d'%START),np.float16(q))
m=(X>-60.73)&(X<-41.)&(Y>-30.0)&(Y<-26.47)
peak0=0
for i in range(START+1,STOP+1):
 lib.step(wave(i),q)
 p=(np.maximum(abs(q[1]),abs(q[2]))+np.sqrt(9.80665*q[0])).max()/(dx*24.*22)
 peak0=max(peak0,p)
 assert np.isfinite(q).all() and np.min(q[0])>=0. and p<.66,(i,p)
 if i%12==0 or i==STOP:
  h=q[0];area=m&(h>.057)
  print(i,'elapsed',round(time.monotonic()-t0,2),'cfl',round(float(peak0),3),'Wetted',np.count_nonzero(area),'Level',np.round(np.percentile((h+z)[area],[0,50,96,100]),2),'Max u',np.round(np.hypot(q[1],q[2])[area].max(),2),flush=True)
 np.save(out/('current%+04d'%i),np.float16(q))
