"""Reproject local run-up from the two heels onto the computed water film.
The curved skin of the run-up and individual ballistic breakaway beads are
subgrid detail. The wet footprint and the speed of the flow drive both.
"""
from outfall import *
from scipy.ndimage import gaussian_filter1d as blur
from alongbrass import unit
NH=45;NC=10
MIST=928;SECONDARY=496
def norm(p):return np.linalg.norm(p,axis=-1)
def scalar(x):return np.asarray(x)[...,None]
def surface(s,y):
 x,z,c,d=profile(s)
 b=c*((np.interp(x,plate.panel[:,0],plate.panel[:,1])-z)+.011*abs(y)/(.478*plate.span))
 return b
def local(p):
 return flatten(plate.project(p))
def sample(field,s,y,f):
 x=(s-field.x[0])/field.dx
 v=(y-field.y[0])/field.dy
 t=(f-field.a)*field.rate
 coord=xyz(t,x,v)
 return np.stack([lookup(field.field[...,i],np.moveaxis(coord,-1,0),order=1,mode='nearest') for i in range(4)],-1)
class Bow:
 def __init__(self,field,proxy=False):
  self.field=field
  # Estimate the centre of the heel pad from the lowest 4-6 cm of the
  # actual heel. This also handles a raised foot and the change of feet.
  poses=field.lid['poses']
  q=np.arange(field.clearance.shape[1])*field.dx-.42
  s=q[None,:,None]+poses[:,0,None,None];y=field.y[None,None,:]
  fromhip=y-poses[:,1,None,None]
  heels=[]
  for side in (-1.,1.):
   z=field.clearance
   mask=(q[None,:,None]>.435)&(side*fromhip>.031)
   if proxy:
    orig=s-poses[:,0,None,None]
    z=.0056+8.7*(orig-.752)**2+9.86*(fromhip-side*.106)**2+.00154*sin(.517*LOC[:,None,None]+side*1.03)
   hz=np.where(mask,z,.18)
   contact=hz.min(axis=(1,2))
   w=np.exp((contact[:,None,None]-hz)/.0033)*mask
   fall=np.sum(w,axis=(1,2)).clip(.0001)
   x0=np.sum(w*s,axis=(1,2))/fall;y0=np.sum(w*y,axis=(1,2))/fall
   valid=contact<.098
   if not any(valid):raise ValueError('No heel geometry in the sampled lid.')
   def gap(xs): return np.interp(LOC,LOC[valid],xs[valid])
   # The bather may have both heels up. Interpolate the rest location in
   # the moving frame to avoid carrying a distant pressure crease forward.
   x0=poses[:,0]+blur(gap(x0-poses[:,0]),.744)
   y0=poses[:,1]+blur(gap(y0-poses[:,1]),.744)
   u=np.gradient(x0,.25)*24.
   v=np.gradient(y0,.25)*24.
   # Incoming film sampled immediately exterior to the wet patch.
   bh=sample(field,x0-.008,y0+side*.054,LOC)
   front=sample(field,x0+.037,y0+.011*side,LOC)
   rear=sample(field,x0-.043,y0-.013*side,LOC)
   dep=np.maximum(bh[:,0],np.maximum(front[:,0],rear[:,0]))
   cap=blur(contact,.59)
   wet=ease(dep+.002-cap,-.0021,.0054)
   gate=ease(x0,field.x[0],field.x[0]+.186)*ease(x0,-.016,-.091)
   impact=blur(wet*gate,.71)
   rel=blur(u-bh[:,1],.91)
   drive=np.clip((abs(rel)+.42*np.abs(v))*.177,.056,1.)*impact
   params=np.column_stack((x0,y0,dep,u,v,bh[:,1],bh[:,2],rel,drive,cap,impact))
   heels.append(params)
   sel=impact>.2
   if any(sel):
    print('Contact',round(side),'at',LOC[sel][0],'to',LOC[sel][-1],
          'peak',drive.max().round(3),'min clearance mm',round(contact.min()*1e3,2),
          'near lip',np.round(params[212:221:4,[0,1,7,8,9]],4).tolist(),flush=True)
   else: print('No low heel on side',side,flush=True)
  self.heel=PchipInterpolator(LOC,np.stack(heels,axis=1),extrapolate=False)
  self.beading()
 def pads(self,f):
  return self.heel(np.clip(f,A,B))
 def crest(self,f):
  # A clear crescent surrounds the heel. The broken ends narrow into
  # downslope threads and collapse back into the film.
  data=self.pads(f)
  x,y,depth,u,v,incoming,sidecurrent,rel,drive,h,wet=data.T[:,:,None,None]
  a=np.linspace(-1.,1.,NH)[None,:,None]
  seg=np.linspace(-1.,1.,NC)[None,None,:]
  si=np.sin(a*1.55);co=np.cos(a*1.55)
  anchor=np.array([-1.,1.])[:,None,None]
  direction=np.tanh(rel*2.)
  energy=.16+.87*abs(direction)
  t=(f-713.+OFFSET)/24.
  p=sin(8.31*a-20.017*t+1.73*anchor)
  q=sin(18.127*a-33.574*t+.38*p+4.08*anchor)
  r=cos(37.736*a+26.63*t-1.77*anchor+1.57*p)
  launch=np.maximum(.0,.67*r+.537*q+.235*p)
  sy=si*(.059+.031*a*a+.026*drive+.014*p*a*a)
  rim=.054+.019*drive+.01*q
  xx=co*rim-(.098+.166*drive)*(abs(a)**4)
  theta=.131*np.tanh((v-sidecurrent)*1.817)
  s=x+direction*xx+seg*(.016+.013*drive)*co-theta*sy
  z=y+sy+seg*(.012+.028*drive)*si+theta*xx
  taper=ease(abs(a),1.01,.687)
  height=depth*(1.-.41*abs(seg))
  flare=(.013+.026*drive)*(1.+.24*p+.24*q+.49*launch**3)
  height=height+((1.-seg**2)**.811)*drive*(.52+.58*taper)*flare
  h=surface(s,z)+height
  air=.173+.45*drive+.095*p+.21*launch**2+.063*seg
  coverage=wet*(.24+.71*drive)*(.21+.79*taper)*(.49+.51*(1.-seg**2))
  coverage*=ease(s,-.016,-.045)*ease(abs(z),.371,.351)
  if not A<=f<=B:coverage*=0.
  return phi(s,z,h),air.clip(.02,.87),coverage.clip(0.,.963)
 def beading(self):
  r=np.random.default_rng(124811+159*RUN)
  # Intact drops break free from the fragmented margins. Populate a stable
  # set of point seeds throughout the shot. The time of birth is continuous.
  self.launch=r.random((MIST,14))
  self.torn=r.random((SECONDARY,13))
 def spray(self,f):
  # Trajectories have finite lifetimes and collide with the brass again.
  a,b,c,d,e,g,k,l,m,n,r,hue,turn,splash=self.launch.T
  age=((f-665.)/24.+a*.278)%.278
  start=f-24.*age
  i=(b>.5).astype('i')
  params=self.pads(start)[np.arange(len(i)),i]
  x0,y0,depth,u,v,bx,by,rel,force,seat,recent=params.T
  phase=.33+f*.03+np.floor(((f-665.)/24.+a*.278)/.278)*.433
  angle=pi*(c-.5)*2.
  duty=sin(angle)
  X=x0+np.tanh(1.5*rel)*.043*cos(angle)
  Y=y0+duty*(.032+.013*d)
  base=surface(X,Y)
  lift=.003+depth*.79+(.016+.009*e)*force
  p=phi(X,Y,base+lift)
  _,_,C,D=profile(X)
  forward=bx+(u-bx)*(.39+.671*e)+(.21+.64*n)*cos(angle)
  flank=.65*v+.35*by+force*duty*(.431+1.141*g)+.23*(d-.5)
  speed=(.144+.246*r)+(1.374*k+.43*turn)*force
  vel=xyz(forward*C-speed*D,flank,forward*D+speed*C)
  # Size-dependent drag with constant gravitational acceleration.
  size=(.00061+.00281*(l**3))*(.82+.22*sin(phase))
  resistance=.739+.0045/size
  dt=-np.expm1(-resistance*age)/resistance
  p+=vel*dt[:,None]
  p[:,2]-=9.81*(age-dt)/resistance
  bottom=np.interp(p[:,0],plate.panel[:,0],plate.panel[:,1])+.011*abs(p[:,1])/(.478*plate.span)
  opacity=recent*ease(force,.051,.216)*ease(p[:,2]-bottom,.003,.017)
  opacity*=ease(abs(p[:,1]),.372,.343)*ease(age,0.,.009)*ease(age,.251,.117)
  opacity*=ease(X,-.025,-.086)*ease(start,A-1,A)*ease(start,B+.3,B-.571)
  opacity*=.41+.57*m
  air=.19+.47*hue
  return p,air,opacity,size
 def ice(self,f):
  # A small halo of pinhead-size water drops stripped from the trailing
  # edges of the free flow. Exposure and motion come from launch time.
  a,b,c,d,e,fl,g,h,k,m,n,r,u=self.torn.T
  age=((f-656.)/24.+a*.262)%.262
  start=f-age*24.
  cycle=np.floor(((f-656.)/24.+a*.262)/.262)
  y=.36*(2.*b-1.)+.011*sin(1.871*cycle+c*13.)
  height,velocity,slip=self.field.discharge(start,y)
  load=ease(velocity,3.67,7.79)
  swept=(.35+.151*fl+.78*load)
  v=velocity*(.88+.231*d)
  side=slip+.21*(2.*g-1.)+(.27+.53*load)*(c-.5)
  z=height+.148+.011*abs(y)/(.478*plate.span)
  spin=.38*e-.19+.65*(k-.336)*swept+.86*load
  age0=age
  r0=.00109+.00307*h**3
  drag=.647+.00293/r0
  dt=-np.expm1(-drag*age0)/drag
  x=plate.length+dt*v
  ys=y+dt*side
  zz=z+spin*dt-9.81*(age0-dt)/drag
  alpha=ease(age,.019,.092)*ease(zz,-.008,.021)*ease(age,.241,.194)
  alpha*=.372+.427*n+.163*load
  return xyz(x,ys,zz),.241+.382*m,alpha,r0
if __name__=='__main__':
 f=Channel(HERE/'cache'/sys.argv[1]);b=Bow(f,'proxy' in sys.argv)
 for t in (665,680,706,713,716,717,718,719,720,721,722,724,728,743):
  a=b.crest(t);p=b.spray(t);q=b.ice(t)
  print(t,len(a[0]),round(float(a[2].max()),3),int(np.sum(p[2]>.06)),int(np.sum(q[2]>.06)))
