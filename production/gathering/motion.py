from track import *
from walk import deck
import npbody as nb
from deckwork import feet
from scipy.ndimage import gaussian_filter1d
def ease(t,lo,hi):
 u=np.clip((t-lo)/(hi-lo),0.,1.)
 return u**3*(10.-15.*u+6.*u**2)
def fade(t,a,b,c,d):
 return ease(t,a,b)*ease(t,d,c)
def player(k):
 m=mesh(k)
 p=P._Player(time,m.sk,m.loc,quaternion(m.root),m.q,m.scale)
 p.orig=m.q;p.raw=m.raw;p.k=k;p.m=m;p.rest=m.rest
 return p
class Actor(nb.Actor):
 def __init__(self,k,p=None):
  self.m=mesh(k);self.f=time;self.extra=None;self.k=k
  if not hasattr(self.m,'weights'):
   self.m.weights=csr_matrix(self.m.w/np.maximum(self.m.w.sum(1,keepdims=True),.01))
  self.update(player(k) if p is None else p)
 def update(self,p):
  self.p=p;self.q=p.q;self.sk=p.sk;self.loc=p.loc;self.scale=p.scale
  self.R=p.root;self.W=p.root*p.scale[:,None,:]
  self.P,self.A=p.pose();self.pos=self.world(self.P)
 def impl(self,f):return self.m.p
def arms(p,field=None):
 f=p.f;k=p.k
 start={(497,1):147.72,(496,-1):148.24}
 for s,j in [(1,7),(-1,14)]:
  active=fade(f,145.,start.get((k,s),149.),209.25,214.) if field is None else field.copy()
  arm=p.oldp[:,j];elbow=p.oldp[:,j+1];hand=p.oldp[:,j+2]
  a,b=elbow-arm,hand-elbow
  x,y,z=hand.T
  reach=ramp(y,-.078,-.239)
  behind=ramp(y,.012,.112)
  forward=gaussian_filter1d(np.gradient(y,.25),3.)
  flex=gaussian_filter1d(.79-.31*reach-.18*behind,3.)
  offset=(.296 if k==496 else .279)-.002*(s<0)
  lateral=offset-.034*reach-.011*behind+.005*np.sin(.31*(f-146.)+.45*s+.21*k)
  clearance={
   (496,1):[(152.9,7.6,2.5),(180.8,4.9,2.6),(209.1,12.4,2.6)],
   (496,-1):[(149.5,5.8,2.8),(167.6,6.2,2.8),(195.5,5.5,2.7)],
   (497,1):[(168.9,10.4,2.9)],
   (497,-1):[(156.,2.7,2.5),(209.,5.4,2.5)]}
  for center,amplitude,width in clearance[k,s]:
   lateral+=.001*amplitude*np.exp(-((f-center)/width)**2)
  old=unit(a+b)
  pole=unit(a-old*dot(a,old)[:,None])
  dx=s*active*(lateral-s*x)
  dy=active*(gaussian_filter1d(y,2.2)-y-.18*forward+.005*np.sin(.39*(f-144.)+.62*s+.58*k))
  tx=x+dx-arm[:,0]
  ty=y+dy-arm[:,1]
  radius=length(a+b)
  radius+=active*(gaussian_filter1d(radius,2.1)-radius-.0052-.0041*flex)
  dz=-np.sqrt(np.maximum(.0,radius**2-tx**2-ty**2))
  ray=xyz(tx,ty,dz)
  n=unit(ray)
  pole=unit(pole+active[:,None]*(gaussian_filter1d(pole,2.35,axis=0)-pole)+xyz(s*.13*active,0.,0.))
  u,v=P._hinge(*p.lengths[j:j+2],ray,pole)
  upper=basis(u,v)@T(basis(a,b))@p.oldr[:,j]
  lower=basis(v,-u)@T(basis(b,-a))@p.oldr[:,j+1]
  deviation=-s*(9.4+1.6*flex-3.7*reach-1.8*behind)*active
  loose=(3.8*np.tanh(forward*34.)-1.8*behind+.9*reach)*active
  spin=s*(-3.8*flex+5.*reach-4.5*behind)*active
  palm=Y(deviation)@Z(spin)@X(loose)@p.oldr[:,j+2]
  import footboard as B
  frame=B._palm_axes(628,s);frame[:,1]*=-s
  roll=(8.7+1.4*behind-5.2*reach+1.3*np.sin(.19*f+.7*k+s))*active
  palm=palm@frame@X(roll)@frame.T
  p.set(j,T(p.oldr[:,j-1])@upper)
  p.set(j+1,T(upper)@lower)
  p.set(j+2,T(lower)@palm)
  p.audit['wrist '+str(s)]=(arm+ray)-hand
  p.audit['elbow '+str(s)]=np.rad2deg(np.arccos(np.clip(dot(unit(u),unit(v)),-1.,1.)))
def candidate(k,hands=True,legs=False):
 p=player(k)
 if hands:arms(p)
 if legs:feet(p)
 p.q[(time<=145.)|(time>=214.)]=p.orig[(time<=145.)|(time>=214.)]
 return Actor(k,p)
def compare_arms(k):
 m=mesh(k);a=candidate(k)
 h=dress(k)
 arms=[arm_data(m,s) for s in [1,-1]];cloth=colliders(k)
 raw=Actor(k)
 for j in [7,8,9,14,15,16]:
  d=np.rad2deg(Rotation.from_matrix(matrix(a.q[:,j])@T(matrix(m.q[:,j]))).magnitude())
  print('joint',j,np.round(d.max(),1))
 for arm in arms:
  shift=a.p.audit['wrist '+str(arm.s)]*1e3
  print(k,'s',arm.s,'wrist range',np.rint(shift.min(0)).astype(int),np.rint(shift.max(0)).astype(int))
  i=I(164.);v=raw.skin(164.,arm.ids)
  print('model err',round(length(v-m.v[i,arm.ids]).max()*1e3,3))
  tests=np.arange(145.,214.01,.5);rows=[]
  for f in tests:
   i=I(f);v=m.v[i].astype(float);v[arm.ids]=a.skin(f,arm.ids)
   tri=v[arm.tri]
   skirt=h.v[i];d,c,ix=signed(skirt,h.tri,v[arm.palm])
   hits=collision(tri,skirt[h.tri])
   pant=v[cloth['pants']];near1=near(v[arm.palm],pant)[0]
   cross=collision(tri,pant)
   rows.append([f,d.min()*1e3,np.percentile(d*1e3,5),len(hits),near1.min()*1e3,len(cross)])
  r=np.array(rows);inner=r[(r[:,0]>=149.5)&(r[:,0]<=208.)]
  print('old skirt hit',cluster(rows0:=list(zip(r[:,0],r[:,3])),.5)[:5])
  print('garment overlap',np.round(inner[inner[:,1].argmin()],1),'min pant',np.round(inner[inner[:,4].argmin()],2),'pants hit',cluster(list(zip(r[:,0],r[:,5])),.5)[:5])
  np.save(sw/('arm%d_%d.npy'%(k,arm.s)),r)
if __name__=='__main__':
 for k in pair:compare_arms(k)
