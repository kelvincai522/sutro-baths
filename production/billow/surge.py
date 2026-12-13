"""Free nappe under the north rider. Variable streamtube width,
advected holes and a trailing low head due to the bather's wake."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D.parent/'hydraulics'),str(D.parent)]
from outfall import *
sys.path.insert(0,str(D.parent / "hydraulics"))
import nappe
from crest import Bow
class Ribbon(Channel):
 def bind(self,bow):
  # Convolve each pad's measured contact history with the transit time
  # down the remaining length of the sheet. The two feet release at
  # quite different times even though they pass the lip together.
  time=np.arange(713.,721.1,.125)
  heel=bow.pads(time)
  log=[]
  for j in range(2):
   foot=heel[:,j]
   x,y,z,u,v,incoming,secondary,rel,drive,gap,impact=foot.T
   delay=-24.*x/np.clip(incoming+.33*np.maximum(rel,0.),2.,7.)
   q=impact*ease(x,-1.74,-.845)
   k=np.arange(716.,733.1,.059)
   w=np.exp(-.5*((k[:,None]-(time+delay))/.62)**2)*q[None,:]
   total=w.sum(1)
   side=(w@(y+secondary*delay/24.))/np.maximum(total,1.e-19)
   drive=total/8.
   log.append(np.stack([side,drive],axis=-1))
  profile=np.stack(log,axis=-1)
  profile[:,1]/=np.max(profile[:,1])
  self.trace=PchipInterpolator(k,profile,axis=0)
 def lip(self):
  super().lip()
  # Newborn lamellae share edges, centerlines change across every release
  # without discontinuities or altered width of the complete discharge.
  self.fixed=.30*self.radius+.70*(WALL/SPOUT)
  self.base=np.linspace(-WALL+WALL/SPOUT,WALL-WALL/SPOUT,SPOUT)[:,None,None]
 def fall(self,f):
  age=self.age;release=f-24.*age;side=self.side
  t=(release-717.)/24.
  def exp(x):return np.exp(x)
  p=self.base
  k0=sin(31.474*p+12.258*t+.577*sin(16.1*p-9.84*t))
  k1=cos(47.53*p-17.921*t+.39*sin(13.8*t+41.67*p))
  k2=sin(82.41*p+31.377*t+.31*cos(53.43*p-23.82*t))
  widths=self.fixed*exp(.528*k0+.376*k1+.287*k2)
  widths*=WALL/widths.sum(0,keepdims=True)
  y=2.*np.cumsum(widths,axis=0)-widths-WALL
  h,u,v=self.discharge(release,y)
  # Exchange momentum between adjacent fluid at the same release time,
  # reducing glass-rod highlights from artificial lateral discontinuities.
  u=.48*u+.52*blur(u,1.68,axis=0)
  v=.37*v+.63*blur(v,1.55,axis=0)
  h=.45*h+.55*blur(h,1.,axis=0)
  p=sin(13.71*y+15.29*t+.84*k0)
  roll=cos(25.21*y+18.63*t+.712*sin(36.9*y-10.67*t))
  swell=sin(46.8*y-23.35*t+.92*roll)
  fine=sin(136.16*y-35.94*t+.47*k2+.64*swell)
  riffle=cos(113.3*y+46.977*t+1.37*sin(34.2*y-21.325*t))
  rip=sin(29.32*t+self.seed+.5*p)
  striae=.521*roll+.378*swell+.236*fine+.108*rip
  # Interrupt on the low side of the heels, then just behind the shorts.
  traces=self.trace(release.clip(716.,733.))
  heels=[];spread=[]
  for j in (0,1):
   offset=(y-traces[...,0,j])/.044
   wake=exp(-.5*offset**2)*traces[...,1,j]
   heels.append(wake);spread.append(wake*offset)
  track=sum(heels)
  x0,y0=np.moveaxis(self.motion(release.clip(711.,730.))[...,:2],-1,0)
  wave=ease(x0,-.48,-.032)*ease(x0,.91,.15)
  stern=ease(x0,-.062,.194)*ease(x0,2.231,.5)
  abeam=(y-y0+.014*riffle+.009*p)
  low=stern*ease(abs(abeam),.27,.084)
  face=wave*exp(-.5*((abs(abeam)-.178)/.072)**2)
  h=h*(1.-.327*low)*(1.-.178*track)
  pressure=ease(h,.0087,.0242)
  draft=ease(u,4.79,8.3)
  eddy=(.33*pressure+.57*draft+.728*abs(v)+.194*track+.416*face).clip(0.,1.)
  # Local gravity integration after leaving the plate. Capillary sheets
  # lift at the junctions but preserve the measured downstream impulses.
  ux=u*(1.+.061*p+.038*roll+.023*swell+.009*fine)
  uy=v+.119*roll+.091*swell+.039*fine+.025*striae+.066*y
  uy+=.178*sum(spread)+np.tanh(abeam*24.)*(.309*face+.117*low)
  uz=-.044+.073*p+.106*swell+.096*roll+.044*riffle+.019*rip
  uz+=eddy*(.194+.24*roll+.116*fine)+.15*track+.229*face
  # Release-age derivative approximates the area stretch in flight.
  dx=age*ux
  dy=y+age*uy
  z=.148+.011*abs(y)/(.478*plate.span)
  dz=z+h+.00144*striae+age*uz-4.905*age**2
  ds=age[0,1,0]-age[0,0,0]
  dist=np.sqrt(sum(np.gradient(x,ds,axis=1)**2 for x in (dx,dy,dz)))
  stretch=(dist/u.clip(.7,None)).clip(.55,17.)
  depth=h/(stretch**.843)
  warp=ease(age,.009,.152)
  thin=ease(depth,.0062,.00087)
  hot=ease(.742*roll-.698*swell+.556*fine+.283*rip,-1.02,.85)
  fray=(.658*thin+.183*ease(stretch,1.12,2.271)+.416*low+.234*track).clip(0.,1.)
  holes=ease(.783*riffle+.486*fine+.413*swell+.254*rip,-.18,1.07)
  edge=widths*(1.-warp*(.052+.072*swell+.094*hot))
  edge*=1.-fray*(.679*warp+.092)*(.593+.415*holes)
  edge*=1.+warp*(.228*striae+.194*riffle)
  lip=edge*side
  dx=dx+age*side*(.043*riffle+.014*rip)
  dy=dy+lip+.00133*warp*sin(138.6*age+27.64*y+.82*swell)
  bead=(1.-side**2)*(.35+.23*rip)+.29*abs(side)**4
  dz=dz+depth*(bead-.302)+lip*(.178*roll+.189*riffle+.094*rip)
  pos=xyz(plate.length+dx,dy,dz)
  froth=.017+.048*warp+.043*abs(side)**6
  froth=froth+(.428*eddy+.124*ease(stretch,1.32,2.74))*(.711+.26*striae)
  froth+=.228*np.maximum(0.,striae+.217*riffle+.176*fine)**2
  # Blink through a recoiling film. Rim darkening and optical depth
  # are transported with the same release times as the water.
  wet=(.166+.81*ease(depth,.00061,.0041))*(.887-.161*warp+.263*hot)
  wet*=1.-.83*fray*holes*ease(age,.012,.148)
  wet*=1.-.796*low
  wet*=1.-.231*track
  wet=wet*(1.-.19*warp*ease(abs(side),.41,1.))
  return pos,froth.clip(.008,.869),wet.clip(.003,.974)

class Stern(Bow):
 def __init__(self,ch,proxy=False):
  super().__init__(ch,proxy)
  ch.bind(self)
def run(dest):
 source=HERE/'cache'/'skim'
 target=HERE/'cache'/dest;target.mkdir(exist_ok=True)
 for k in source.iterdir():
  if k.is_file() and k.suffix in ['.txt','.npz','.bin']:
   p=target/k.name
   if not p.exists():p.symlink_to(k)
 nappe.Bow=Stern;nappe.Channel=Ribbon
 nappe.store(dest)
 original=np.load(source/'packed'/'domain.npz')
 result=np.load(target/'packed'/'domain.npz')
 for k in original.files:assert np.array_equal(original[k],result[k]),k
 print('All domains and point radii unchanged.',flush=True)
if __name__=='__main__':run(sys.argv[1])
