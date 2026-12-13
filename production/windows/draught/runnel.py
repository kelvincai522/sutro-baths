"""Redistribution of the fast surface layer running out of a collapsing breaker.
The sheltered sand under the tramway is not in this sub-domain.
"""
from pathlib import Path
import sys,time,math
from numba import njit
D=Path(__file__).resolve().parent
S=D.parent/'strand'
sys.path.insert(0,str(S))
from skin import *
DEST=D/'field'
@njit(cache=True,fastmath=True)
def send(H,U,V,gain,eddy,strand,floor,travel,ds):
 # Carry only the thin, moving upper layer. Stop at a stone or the
 # maximum height given by the local velocity head. Scatter around
 # the mapped trajectory with a compact bilinear kernel.
 h,w=H.shape
 plus=np.zeros_like(H)
 minus=np.zeros_like(H)
 for j in range(1,h-1):
  for i in range(1,w-1):
   depth=H[j,i]
   if gain[j,i]<.0001 or depth<.002:continue
   u,v=U[j,i],V[j,i]
   if u*u+v*v<.35:continue
   mass=gain[j,i]*min(depth,.494)
   z=floor[j,i]+min(depth,.286)+(u*u+v*v)*.0311
   # First moments are biased near the foot of the roller. Faster
   # strands of runoff extend almost a metre farther up the beach.
   sigma=eddy[j,i]
   a=travel*(1.+max(-.36,min(.42,strand[j,i])))
   for k in range(1,15):
    q=k/14.
    s=a*q*(1.01-.118*q)/ds
    twist=.132*sigma+.049*math.sin(k*2.21-1.81*sigma)
    x=i+s*(u-v*twist);y=j+s*(v+u*twist)
    ii=int(x);jj=int(y)
    if ii<0 or ii>=w-1 or jj<0 or jj>=h-1:break
    p=x-ii;r=y-jj
    gw=(1.-r)*((1.-p)*floor[jj,ii]+p*floor[jj,ii+1])+r*((1.-p)*floor[jj+1,ii]+p*floor[jj+1,ii+1])
    if gw>z:break
    m=mass*((15.-k)/105.)
    minus[j,i]+=m
    plus[jj,ii]+=m*(1.-p)*(1.-r)
    plus[jj+1,ii]+=m*(1.-p)*r
    plus[jj,ii+1]+=m*p*(1.-r)
    plus[jj+1,ii+1]+=m*p*r
 return plus,minus
def main(tag,travel=.395,frac=.78):
 t0=time.monotonic()
 folder=D/tag;folder.mkdir(exist_ok=True)
 support=curve(soil,.373,.978)*FADE*curve(Y,-50.,-44.57)*curve(X,-47.1,-43.)
 rand=fine(922821)
 l1,l2,l3,l4,bar,high=[rand(x) for x in (.853,1.867,3.487,6.,2.781,.676)]
 zero=np.zeros_like(X);p0=zero
 behind=zero
 airmem=zero
 damp=zero
 head=zero
 def shift(a,x,y):return cv2.remap(np.float32(a),I+np.float32(x),J+np.float32(y),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 base=np.float32(soil+np.minimum(bump,.625))
 for f in range(-2,291):
  raw=np.load(out/('water%+04d.npy'%f)).astype('f')
  z0,pig0,live0,shine0=np.moveaxis(raw,2,0)
  h,u,v=np.load(S/'store'/'parade'/('wet%+04d.npy'%f)).astype('f')
  rain=np.hypot(u,v)
  t=(f-93.)/24.
  a=blur(u,1.15);b=blur(v,1.15)
  dz=np.maximum(0.,z0-base)
  front=shift(h,a*.316/dx,b*.316/dx)
  bore=curve(h-front,.018,.294)
  # Applied only on a thin and fast sheet moving into shallower
  # water over the natural sand bed. The longer swell is unaltered.
  fast=curve(rain,.841,2.383)*curve(.823*u+.57*v,.237,1.19)
  width=blur(bore*fast,3.37)
  moving=blur(fast,1.647)
  # Spread the source on the shoreward face as well as the back of
  # the bore. Avoid drawing a second trough parallel to the leading edge.
  offer=frac*moving*support*curve(dz,.004,.164)*(.22+.78*width)
  cross=l3*np.float32(math.cos(t*2.231))+.684*bar*np.float32(math.sin(t*2.231))+.358*l2
  along=.165*l4+.126*l3+.07*l2+.101*shift(l4,-.94*t/dx,-.774*t/dx)
  avx,avy=blur(fast*u,1.873),blur(fast*v,1.873)
  mean=np.maximum(.041,blur(fast,1.873))
  give,take=send(dz,avx/mean,avy/mean,offer,.774*cross,along,base,travel,dx)
  diff=abs(float(give.sum(dtype='d')-take.sum(dtype='d')))
  assert diff<.00026,(f,diff)
  # Diffuse the narrow volume laterally but stop at the visible
  # shingle. Current depth is read from the same mapped water mesh.
  active=curve(bump,.102,.012)
  spread=blur(give,1.388)*active
  give2=.161*blur(give,.62)+.839*spread
  if give2.sum()>.0001:give2*=take.sum()/give2.sum()
  thin=curve(dz,.112,.006)
  # Water left on the bed between two swash tongues persists
  # briefly while air escapes, darkening the adjacent sand.
  head=np.maximum(give2,head*.78)
  thickness=np.maximum(.0,dz-blur(take,1.117)+give2)
  seed=curve(dz,.102,.011)
  rim=blur(seed,5.33)
  # Reconstruct the slope of the face as water peels off the tongue.
  # Keep the contact shallow where a new packet runs over bare sand.
  collapse=curve(rim,.013,.364)*clip(support+.096)*curve(blur(width,3.165),.014,.295)
  throat=blur(thickness,2.187)
  lead=throat*(.124+.233*curve(dz,.049,.271))
  layer=thickness*(1.-.856*collapse)+lead*collapse
  thickness=layer
  diff=curve(blur(np.abs(take)+give2,1.),.0,.013)*support
  margin=clip(.618+.221*l2-.167*high+.23*l3-.186*cross)
  # The thin wash can run out onto dry sand before bubbles arrive.
  # Hold this volume for a few shutters, where a cluster of stones
  # deflects the returning stream.
  film=blur(head,2.348)*thin*(1.-.873*curve(bump,.021,.119))
  h0=thickness+.0232*thin*margin*curve(head,.0012,.026)
  rim2=curve(film,.001,.032)*curve(soil,.502,.86)*support
  h0+=rim2*(.0071+.018*margin)*curve(h0,.105,.0087)
  diff=np.maximum(diff,rim2)
  h0+=curve(h0,.063,.003)*.022*clip(margin-.267)*curve(head,.0,.02)
  h0=np.maximum(0.,h0)
  skin=curve(h0,.00076,.0107)
  h1=base+h0
  # Reduce the near vertical step and smooth the draining ramp,
  # retaining small surface ridges and the moving turbulent core.
  h2=soil+blur(h0,1.128)+np.minimum(bump,.18)
  h3=h1*(1.-.739*active)+h2*.739*active
  h3+=.017*curve(h0,.008,.101)*(.453*l1+.321*l2+.535*cross)
  wet=clip(curve(h0,.0009,.013)*diff)
  ramp=h3*skin+(soil-.018)*(1.-skin)
  zsea=z0+diff*(ramp-z0)
  curtain=clip(give2/(give2+dz+.001))
  air=clip((.291+.201*cross+.223*l2+.154*l3-.137*high)+.168*curve(give2,.005,.048))
  air*=curve(h0,.003,.067)
  airmem=np.maximum(airmem*.691,air*curtain)
  white=pig0*(1.-curtain)+airmem
  white+=.0371*l1*curve(h0,.009,.073)
  white=clip(white*(.38+.62*curve(h0,.026,.278))*(1.-.136*collapse))
  white+=.037*clip(margin-.372)*rim2*clip(dz*20.)
  live=live0+diff*(.104*curtain-.619*live0)
  pig=pig0+diff*(white-pig0)
  damp=np.maximum(damp*(.935+.042*margin),wet)
  shine=np.maximum(shine0,damp)
  result=np.float16(np.dstack((zsea,pig,live,shine)))
  assert (np.isfinite(result)).all()
  assert np.max(abs(result[::3,0,:].astype('f')-raw[::3,0,:]))==0
  np.save(folder/('water%+04d.npy'%f),result)
  if f%32==0 or f==290:
   print(f,'secs',round(time.monotonic()-t0,1),'volume redistributed',round(float(take.sum()*dx**2),3),'m3,','new wet sand',round(float(np.sum((h0>.011)&(dz<.002)&(diff>.62))*dx**2),3),'m2',flush=True)
if __name__=='__main__':main(sys.argv[1],*map(float,sys.argv[2:]))
