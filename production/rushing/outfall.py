"""The brass run and the free nappe at the lower end of the slide.
Local x (first dimension) follows the descent, y is across the plate.
Packed fields are measured relative to the brass, to retain mm precision.
"""
from fields import *
from scipy.ndimage import gaussian_filter1d as blur
from scipy.ndimage import map_coordinates as lookup
from scipy.interpolate import PchipInterpolator
from numpy import sin,cos,pi
import argparse,time
NS,NY=392,68
SPOUT,NSTEP,WIDTH=65,43,4
WALL=plate.edge-.00265
# The bed starts at x=0 in these local coordinates.
def xyz(a,b,c):return np.stack(np.broadcast_arrays(a,b,c),-1)
def phi(s,y,h):
 u,z,C,D=profile(s)
 return xyz(u-D*h,y,z+C*h)
def pair(x,n):
 p=np.clip(x,0,n-1.00001)
 i=np.floor(p).astype(int);d=p-i
 return i,d
def linear(a,idx,c):
 return a[idx]+(a[idx+1]-a[idx])*c
def bulk(a,signal):
 t=signal
 i,d=pair(t,len(a))
 return linear(a,i,d)
class Channel:
 def __init__(self,p):
  self.folder=Path(p)
  r=np.load(p/'bed.npz')
  for k in r.files:setattr(self,k,r[k])
  self.n=len(self.x);self.m=len(self.y)
  self.dx=self.x[1]-self.x[0]
  self.dy=self.y[1]-self.y[0]
  self.a,self.b,self.rate,self.more=np.loadtxt(p/'span.txt',int)
  self.field=np.memmap(p/'fields.bin',mode='r',dtype=np.float32,shape=(1+self.rate*(self.b-self.a),self.n,self.m,4))
  jet=np.memmap(p/'jet.bin',mode='r',dtype=np.float32,shape=(1+self.more*(self.b-self.a),4,self.m,3))
  # Smooth irregularities below the simulation grid but keep the spikes.
  self.jet=gaussian_filter(.81*jet[:,0]+.19*jet[:,1],(.493,.551,0)).astype('d')
  self.grid()
  self.lip()
  self.lid=np.load(p/'lid.npz')
  self.motion=PchipInterpolator(self.lid['t'],self.lid['poses'],extrapolate=True)
  self.clearance=self.lid['h']
 def grid(self):
  # Density chosen in angle and arc length, with further cuts near the lip.
  u=np.linspace(0.,1.,NS)[:,None]
  s=-EDGE*(1-u)**1.221
  t=np.linspace(-1.,1.,NY)[None,:]
  start=.49+.51*ease(s+EDGE,0.,2.683)
  y=WALL*(start*t-.93*(1.-start))
  i,di=pair((s-self.x[0])/self.dx,self.n);j,dj=pair((y-self.y[0])/self.dy,self.m)
  self.stencil=(i,j,di[...,None],dj[...,None])
  self.s=s;self.z=y
  x,h,c,d=profile(s)
  self.floor=(np.interp(x,plate.panel[:,0],plate.panel[:,1])-h)*c+c*.011*abs(y)/(.478*plate.span)
  v0=np.median(self.field[23:92:4,:,:,1],axis=(0,2))
  inv=1./blur(v0,3).clip(.717,8.)
  path=np.cumsum(inv)*self.dx
  self.phase=np.interp(s,self.x,path)-path[-1]
  self.phase+=(s-self.x[0]).clip(max=0.)*inv[0]
  self.axes=xyz(x,y,h)
  self.normal=xyz(-d,0.,c)
  self.rest=self.axes+self.normal*self.floor[...,None]
 def read(self,f):
  i,j,di,dj=self.stencil
  k,t=pair((f-self.a)*self.rate,len(self.field))
  def sample(a):
   q=a[i,j]*(1.-di)+a[i+1,j]*di
   r=a[i,j+1]*(1.-di)+a[i+1,j+1]*di
   return q+(r-q)*dj
  return sample(self.field[k])*(1.-t)+sample(self.field[k+1])*t
 def plate(self,f):
  h,u,v,wet=np.moveaxis(self.read(f),-1,0)
  s=self.s;y=self.z
  t=(f-688.+OFFSET)/RATE
  a=self.phase-t
  # Short capillary ripples ride on the fluid. Their material travel time
  # through the bend comes from the computed speed, not a uniform UV slide.
  p=sin(18.62*a+22*y+.691*sin(9.05*a-34*y))
  r=cos(44.62*a+41*y-.52*sin(32.55*a+31*y))
  q=cos(13.4*a-134.*y+.47*sin(27*a+45*y))
  d=sin(64.7*a-77*y+.91*r)
  streak=.61*cos(173*y+5.17*a+.91*p)+.39*sin(221.8*y-7.4*a+.371*r)
  wave=.119*p+.128*r+.149*q+.066*d+.137*streak
  load=ease(h,.006,.023)
  amplitude=np.minimum(h*.884,.0074)*wave*(1.-wet*.928)
  h0=(h+amplitude).clip(.00034,.089)
  p=self.rest+self.normal*h0[...,None]
  residual=np.maximum(abs(u-blur(u,7,axis=1))-.081,0.)
  twist=np.minimum(1.,.69*abs(v)+.301*residual)
  slope=np.abs(np.gradient(h,y[0,1]-y[0,0],axis=1))*startwidth(y)
  white=.013+.054*np.maximum(streak,.0)**3+.108*np.maximum(q*.57+.48*r,0.)**2
  white+=(.157*load+.274*twist+.229*ease(slope,.32,1.41))*(.72+.37*d)
  white*=.686+.314*ease(s,-7.31,-5.97)
  weight=ease(h0,.00061,.00399)*(.515+.183*twist+.23*load+.087*d+.061*streak)
  return p,white.clip(0.,.815),weight.clip(0.,.966)
 def lip(self):
  rand=np.random.default_rng(748127+417*RUN)
  # Uneven widths produce clusters of clear lamellae and narrow streamers.
  d=rand.uniform(.39,1.75,(SPOUT,))**.87
  edges=2.*WALL*np.r_[0.,np.cumsum(d/d.sum())]-WALL
  self.centre=.5*(edges[1:]+edges[:-1])[:,None,None]
  self.radius=.5*np.diff(edges)[:,None,None]
  self.wisp=rand.normal(size=(SPOUT,1,1)).clip(-2.,2.)
  self.seed=rand.uniform(-pi,pi,(SPOUT,1,1))
  self.age=np.linspace(0.,.224,NSTEP)[None,:,None]
  self.side=np.array([-1.,-.362,.412,1.])[None,None,:]
  self.tug=rand.uniform(.84,1.21,self.centre.shape)
  self.vary=rand.uniform(.69,1.29,self.centre.shape)
  self.fallplane=xyz(np.broadcast_to(plate.length+3.671*self.age,(SPOUT,NSTEP,WIDTH)),
                     self.centre+self.side*self.radius,.153-4.905*self.age*self.age)
 def discharge(self,f,y):
  i,di=pair((f-self.a)*self.more,len(self.jet))
  j,dj=pair((y-self.y[0])/self.dy,self.m)
  a=self.jet[i,j]*(1.-dj[...,None])+self.jet[i,j+1]*dj[...,None]
  b=self.jet[i+1,j]*(1.-dj[...,None])+self.jet[i+1,j+1]*dj[...,None]
  return np.moveaxis(a+(b-a)*di[...,None],-1,0)
 def fall(self,f):
  y=self.centre;age=self.age;side=self.side
  release=f-age*24.
  h,u,v=self.discharge(release,y)
  t=(release-717.+OFFSET)/24.
  roll=cos(39.1*y+9.64*t+.69*cos(16.6*y+23.55*t))
  wind=sin(92.65*y-12.42*t+.388*sin(17.51*t-31.63*y))
  noise=sin(self.seed+31.697*t+wind)
  riffle=sin(153.702*y+17.744*t+.743*cos(35.986*t+8.92*y))
  ribbons=.61*roll+.337*wind+.111*noise
  # Axial and transverse discharge are conserved at the lip. Tiny
  # perturbations create the threads of the separating sheet.
  pressure=ease(h,.0072,.027)
  draft=ease(u,4.13,7.8)
  turbulence=np.minimum(1.,.346*pressure+.81*draft+.67*abs(v))
  ux=u*(1.+(.049*wind+.039*roll+.025*noise+.019*self.wisp))
  uy=v+.056*ribbons+.026*noise+.049*y
  uz=.031*wind+.055*ribbons+.023*riffle+.013*self.wisp+.019*noise-.009
  uz+=turbulence*(.194+.158*roll+.118*wind)
  # Compression and extension estimated by distance to the cold adjacent
  # departure-time curve. Ribbons tend to narrow as they stretch.
  dx=age*ux
  dy=y+age*uy
  lip=.148+.011*abs(y)/(.478*plate.span)
  dz=lip+h+.0015*riffle+age*uz-4.905*age**2
  ds=self.age[0,1,0]-self.age[0,0,0]
  dist=np.sqrt(sum(np.gradient(k,ds,axis=1)**2 for k in (dx,dy,dz)))
  length=(dist/np.maximum(u,.74)).clip(.67,17.)
  film=h/(length**.838)
  pull=ease(age,.01,.185)
  # Capillary retraction of the rim accelerates in the thin wake.
  edge=self.radius*(1.-pull*(.084+.178*self.tug+.099*ribbons))
  edge=edge*(1.-ease(film,.00455,.00084)*(.81*ease(age,.01,.116)+.112))
  edge*=1.+pull*(.098*wind+.126*riffle+.084*noise)
  dx=dx+.098*age*side*(.19*riffle+.35*noise)
  dy=dy+edge*side+.00096*pull*sin(age*128.+71*y+.74*wind)
  bead=(1.-side**2)*(.383+.245*noise)+.341*abs(side)**4
  dz=dz+film*(bead-.291)+edge*side*(.318*riffle+.133*noise+.258*wind)
  pos=xyz(plate.length+dx,dy,dz)
  foam=.042+.084*ease(age,.065,.183)+.07*abs(side)**6
  foam=foam+(.45*turbulence+.204*ease(length,1.3,2.6))*(.83+.26*noise)
  foam+=.191*np.maximum(0.,.613*noise+.48*riffle+.23*wind)**2
  # Tiny gaps and clear streaks evolve at the advection speed of the water.
  ripple=ease(.61*riffle+.64*noise+.25*wind+.117*self.wisp,-.72,.75)
  pattern=ease(film,.00057,.00358)
  weight=(.228+.766*pattern)*(.848-.307*pull+.248*ripple)-.129*pull*(1.-pattern)
  weight=weight*(1.-.25*pull*ease(abs(side),.36,1.))
  return pos,foam.clip(.01,.914),weight.clip(.012,.981)
def startwidth(y):
 return np.abs((y[0,-1]-y[0,0])/(y[:,-1]-y[:,0]))[:,None]
if __name__=='__main__':
 p=HERE/'cache'/sys.argv[1]
 c=Channel(p)
 for f in (672,685,704,717,719,720,721,722,723,724,725,726,727,730,737,749):
  h,u,v=c.discharge(f,c.centre)
  base=c.plate(f)
  fall=c.fall(f)
  for q in (base,fall):
   assert all(np.isfinite(o).all() for o in q)
   assert q[0].shape[:-1]==q[1].shape==q[2].shape,tuple(o.shape for o in q)
  print(f,'lip %4.1f L/s' % (1e3*np.sum(2.*c.radius*h*u)),'speed %4.2f..%4.2f' % (u.min(),u.max()),'air %.3f opacity %.3f..%.3f' % (np.mean(fall[1]),np.mean(base[2]),np.mean(fall[2])))
