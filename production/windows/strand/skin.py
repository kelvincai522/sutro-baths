"""Solve froth transport separately from incident phase velocity. Store the thin wet film and the visible tide."""
from basin import *
from scipy.ndimage import gaussian_filter
import time
out=S/'field';out.mkdir(exist_ok=True)
a=np.load(S/'bank.npz')
z,soil,bump,edge,datum,gravel=(a[k] for k in ('bed','soil','bump','edge','datum','cover'))
clip=lambda q:np.clip(q,0.,1.)
def blur(q,s):return cv2.GaussianBlur(q,(0,0),s,borderType=cv2.BORDER_REPLICATE)
def swell():
 # Where the coastal water is continuous, blend gradually back into
 # the surrounding water. Keep the original mesh heights on every rim.
 shape=curve(edge,.43,2.88)*curve(soil,-1.362,.192)
 zone=curve(X,-51.38,-47.1)*curve(Y,-28.79,-31.53)*curve(soil,.01,.768)
 return np.float32(shape*curve(X,-52.,-48.3)),np.float32(shape*zone)
FILL,FADE=swell()
J,I=np.mgrid[:H,:W].astype('f')
maps=cv2.convertMaps(I*(1./3.),J*(1./3.),cv2.CV_16SC2)
def ref(f):
 old=water(max(-2,min(f,290)))[iy:iy+201,ix:ix+169]
 return cv2.remap(old.astype('f'),*maps,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def fine(seed):
 rng=np.random.default_rng(seed)
 def field(sd):
  u=blur(rng.standard_normal((H,W),'f'),sd)
  return u/max(.001,np.std(u))
 return field
def carry(x,v,u):
 x,v,u=np.float32(x),np.float32(v),np.float32(u)
 mx=I-v;my=J-u
 fwd=cv2.remap(x,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 back=cv2.remap(fwd,I+v,J+u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 candidate=fwd+.416*(x-back)
 # Limit using the four old samples around the *origin* of the forward
 # trace. At the faster leading edge this may be four cells away.
 a=cv2.remap(cv2.erode(x,None),mx,my,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
 b=cv2.remap(cv2.dilate(x,None),mx,my,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
 return np.maximum(a,np.minimum(b,candidate))
def make(tag,end=290,first=-2,folder=out):
 t0=time.monotonic()
 td=S/'store'/tag
 folder.mkdir(exist_ok=True,parents=True)
 rand=fine(42143)
 phi0,phi1,phi2,phi3,phi4=[rand(x) for x in (1.23,1.46,2.93,4.217,8.525)]
 rags=rand(.795)
 # The characteristic speed at the toe of a broken wave is greater
 # than the speed of the particles in it. Follow this travelling front
 # with the peak of a narrow dispersive band.
 tx,ty=.814,.58087
 ax=(X+39.0)*tx+(Y+42.4)*ty
 bx=-(X+39.0)*ty+(Y+42.4)*tx
 cross=bx+.137*np.sin(2.76*ax+1.076*bx)+.081*np.cos(2.074*ax-4.08*bx)
 fold=0.
 bank=rand(1.195);cells0=rand(2.872)
 def shift(a,u,v):return cv2.remap(np.float32(a),I+np.float32(u),J+np.float32(v),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 capillary=clip(1.-.144*phi3+.133*phi2-.086*phi1+.19*rags)
 period=clip(.641+.166*phi4+.123*phi1-.098*rags)
 trail=np.exp(-1./(24.*(.413+.881*period)))
 lag=np.exp(-1./(24.*(.884+1.636*capillary)))
 depth=np.load(td/'wet-073.npy')[0].astype('f')
 fresh=clip(depth*47.)
 ice=fresh*.49
 veil=lag*fresh
 outflow=np.zeros_like(depth)
 uo,vo=outflow,outflow
 germs=np.dstack((ice,.117*fresh,.306*phi2+.512*phi1))
 fleck=np.zeros_like(fresh)
 aer=clip(.25+.75*gravel)
 for f in range(-72,end+1):
  h,u,v=np.load(td/('wet%+04d.npy'%f)).astype('f')
  ref0=ref(f)
  value=soil+np.minimum(bump,1.61)
  speed=np.sqrt(u*u+v*v)
  t=f/24.
  # Surface tension alters runnels as the sheet empties between the
  # pebbles. Track the attached film in the ground frame for drying.
  touch=curve(h,.00066,.0093)
  skin=curve(h,.00037,.0041)
  fresh=np.maximum(fresh*trail,touch)
  veil=np.maximum(veil*lag,skin)
  prior=depth
  rise=(h-depth)*24.
  depth=h
  short=curve(h,0.,.057)
  wet=curve(h,.00052,.0147)
  haze=curve(h,.11,.008)
  fade=curve(h,.003,.053)
  zeta=z+h
  # Stop crests forming on the dry backs of boulders.
  rho=blur(fade,1.34)
  fluid=blur(fade*zeta,1.34)/np.maximum(rho,.0007)
  sy,sx=np.gradient(fluid,dx)
  steep=np.sqrt(sx*sx+sy*sy)*curve(rho,.32,.76)
  dvdx=np.gradient(v,dx,axis=1);dudy=np.gradient(u,dx,axis=0)
  vort=blur(dudy-dvdx,1.03)
  compress=-blur(np.gradient(u,axis=1)+np.gradient(v,axis=0),1.)/dx
  spins=np.float32(.371*np.sin(2.5*t))*phi0+np.float32(.309*np.cos(2.5*t))*phi1+.593*phi2*np.sin(1.591*t+phi3*.294)+.346*phi3
  eddy=spins*(.095+.15*clip(speed*.791)+.23*germs[:,:,1])
  dy0,dx0=np.gradient(eddy)
  velx=(.493*u+.507*uo+.421*dy0)*(.72+.28*wet)
  vely=(.493*v+.507*vo-.421*dx0)*(.72+.28*wet)
  cells=carry(germs,velx/(24.*dx),vely/(24.*dx))
  concentration,live,rope=np.moveaxis(cells,2,0)
  uo,vo=u,v
  # Turbulence generated where the incoming bore collapses, where two
  # flows converge, and at the tips of waves wrapping the rock.
  crash=curve(rise,.138,1.68)*curve(steep,.117,.709)*curve(rho,.25,1.)
  pile=curve(compress,1.01,5.36)*curve(speed,.458,1.23)
  boil=curve(abs(vort),1.04,6.165)*curve(speed,.492,2.116)*fade
  run=curve(rise,.006,.291)*curve(h,.105,.0085)*curve(speed,.47,1.718)*curve(h,.001,.025)
  stumble=curve(steep,.451,1.419)*curve(speed,.411,1.632)*short*aer
  source=clip(.637*crash+.494*pile+.186*boil+.174*run+.389*stumble)*wet
  # The older row of breakers continues to feed foam from the open water.
  # Carry enough old air forward for the lace on the exposed strand.
  draw=curve(X,-41.8,-49.)*curve(h,.113,.932)
  source+=.071*draw*ref0[:,:,1]*fade
  decay=.9907-.0254*haze-.016*curve(compress,-.32,-2.896)
  density=1.-(1.-concentration*decay)*np.exp(-source)
  live=1.-(1.-live*.855)*np.exp(-source*1.257)
  wash=clip(density+.0361*curve(speed,.466,1.884)*curve(h,.024,.141)*(1.-density))
  # On the backwash a small fraction of the moving film strands on
  # the sand. The wet mark and the bubbles have different lifetimes.
  retreat=curve(rise,.0,-.077)*curve(h,.072,.012)
  fleck=np.maximum(fleck*.819,retreat*wash*curve(h,.00034,.019))
  wash*=.428+.572*skin;live*=.513+.487*wet
  rope=np.clip((rope+.164*spins+.088*rags+.137*phi4)*.908,-2.7,2.7)
  rope=rope*wet+phi0*(1.-wet)
  germs=np.float32(np.dstack((wash,live,rope)))
  if f<first:continue
  # Micro relief from the gravity waves vanishes in shoe-sole depth.
  # At very small depth the continuous surface breaks among grains.
  micro=.00287*phi1-.0025*phi2+.00163*rags+.00134*phi4
  detail=(.0057*rope+.0059*spins)*curve(h,.0,.117)
  lift=live*(.0481*fade+.019*wet)*(.864+.414*spins+.257*rope)
  lost=curve(h,.009,.00045)
  drain=soil-.019-.016*capillary
  zsea=(soil+h+np.minimum(bump,.312))*(1.-lost)+lost*drain
  # Smooth the top over solid chips which stand clear of the wet edge,
  # to stop the water drawing polygonal spires around each rock.
  dil=blur(touch,.948)
  shell=blur(zsea*touch,.948)/np.maximum(.0001,dil)
  fill=curve(bump,.0074,.122)*curve(dil,.027,.223)
  zsea+=fill*(shell-zsea)
  zsea+=micro*(1.-short)+detail+lift
  # Small gravity waves from the wide field survive in deeper water only.
  lo=blur(ref0[:,:,0],2.936)
  zsea+=curve(h,.073,.656)*np.clip(ref0[:,:,0]-lo,-.129,.129)
  fluff=.673*wash+.186*rope*wash+.127*spins*wash+.258*live
  pigment=clip(.133*wash+fluff+.154*density+.042*wet)
  settled=fleck*clip(.573+.264*phi0+.318*rags+.29*rope)
  pigment=clip(pigment*skin+settled*(1.-skin))
  sheen=clip(.786*fresh+.214*veil)
  # The wet-dry contact travels fastest in the slots between stones.
  # Resolve the short waves against a steep front without bending the
  # reflected long swell or the perimeter. Perturb the flow sampling
  # and the air field with the same wave phase.
  age=np.float32((f-94.)/24.)
  st=ax-age*2.636
  along=(.125*np.sin(2.46*cross-.91*age+.815*st)+.123*np.cos(3.916*cross+1.437*st-2.333)+
     .081*np.sin(6.424*cross-1.16*st+.346*age)+.057*np.sin(11.94*cross+1.847*st))
  ed=np.float32(.112*shift(cells0,-age*1.105/dx,-age*.707/dx)+.048*spins+.039*phi1)
  disp=along+ed
  transverse=.312*along-.784*ed+.057*phi2
  fu=(tx*disp-ty*transverse)/dx
  fv=(ty*disp+tx*transverse)/dx
  bore=blur(np.maximum(.186*live,.68*crash+.47*run),1.77)
  around=curve(blur(cv2.dilate(bore,np.ones((13,13),'uint8')),1.77),.034,.332)
  # Continue the broken edge out over the last film of draining water.
  # Near a rock the barrier is fixed, so reduce the shift locally.
  energy=around*curve(blur(bump,1.1),.089,.012)
  contact=curve(h,.018,.0021)
  cloud=np.dstack((zsea,pigment,live,wash))
  alt=shift(cloud,fu,fv)
  swirled=np.maximum(0.,alt[:,:,0]-soil)
  toe=energy*curve(swirled,.038,.179)
  mscale=energy
  alt[:,:,0]-=np.minimum(.164,swirled)*(.28+.1*spins)*contact
  zsea+=(alt[:,:,0]-zsea)*mscale
  live+=(alt[:,:,2]-live)*mscale
  wash+=(alt[:,:,3]-wash)*mscale
  pigment+=(alt[:,:,1]-pigment)*mscale
  high=curve(wash,.415,.94)
  haze0=.866+.212*rope+.169*spins+.085*phi1+.095*phi4
  rel=.88+.117*phi1+.126*cells0+.165*rope+.108*rags
  # Air is unevenly distributed inside a plunging breaker. Thin,
  # translucent areas coexist with opaque groups of bubbles.
  dry=clip(.68*pigment+.163*wash*rel+.063*haze0)
  white=clip(.278+wash*(.31+.21*rel)+.147*live+.132*spins+.117*rope+.089*phi1)
  pigment=clip(dry*(1.-high)+white*high)
  pigment+=.127*toe*(.51+.271*phi2)
  ripple=(.024*phi2+.0098*phi1+.013*rags+.032*rope+.022*spins)
  zsea+=ripple*curve(zsea-soil,.0,.094)*clip(1.02*live+.57*high+.416*energy)
  # Fresh surf spreads laterally as air rises. Keep a short-lived
  # transparent fringe on the wet side of the leading edge.
  zsea=blur(zsea,.317)
  pigment=clip(pigment)
  a=np.stack((zsea,pigment,live,sheen),axis=2)
  q=ref0+(a-ref0)*FILL[:,:,None]
  assert np.isfinite(q).all()
  assert np.max(abs(q[::3,0,:]-ref0[::3,0,:]))==0
  np.save(folder/('water%+04d.npy'%f),q.astype('f2'))
  if f%20==0 or f==end:
   zone=(Y<-33.)&(Y>-43.)&(X>-47.)&(h>.008)&(X<-27.)
   lam=(~zone)&(soil>1.21)&(soil<1.94)&(Y<-32.)&(Y>-43.)&(h<.001)
   print(f,'secs',round(time.monotonic()-t0,1),'foam',np.percentile(pigment[zone],[5,50,95]).round(3),'live',round(float(np.mean(live[zone])),2),'damp',np.percentile(sheen[lam],[15,50,85]).round(2),flush=True)
if __name__=='__main__':
 make(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 290)
