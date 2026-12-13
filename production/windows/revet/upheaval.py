"""Evolve transported air, short-lived caps and receding water in the rock pools."""
from basic import *
import json
def crop(x):return np.clip(x,0.,1.)
def blur(x,s):return cv2.GaussianBlur(x,(0,0),s,borderType=cv2.BORDER_REPLICATE)
def layers():
 # Feather to both parent grids *before* the contact reaches them.
 # Near the east end of the toe there is a wedge of exposed beach.
 a=curve(X,-66.9,-60.77)*curve(X,-31.709,-37.619)
 b=curve(Y,-35.612,-31.091)*curve(Y,-21.992,-24.77)
 return np.float32(a*b*curve(edge,.68,2.51))
strength=layers()
new=curve(X,-66.51,-60.951)*curve(X,-34.83,-42.967)*curve(Y,-34.879,-31.041)*curve(Y,-21.034,-24.556)
def shell():
 # Guarantee the same topology as the first patch and equal elevation
 # at the shared rim where the fronts of two waves cross.
 cover=np.zeros_like(z);cover[fine]=s['area'].reshape(601,505)[adj]
 old=matched(B);old[fine]=s['bed'].reshape(601,505)[adj]
 floor=old+strength*(z-old)
 wet=cover+(1.-cover)*strength
 coarse=np.arange(iy,iy+102)[:,None]*(len(x)-1)+np.arange(ix,ix+209)
 smaller=np.arange(3*(iy-iyb),600)[:,None]*504+np.arange(0,3*(ix+209-ixb))
 faces=np.arange(R*C,dtype='i').reshape(R,C)[:-1,:-1].ravel()[:,None]+np.int32([0,1,1+C,C])
 return dict(w=C,h=R,faces=faces,ix=ix,iy=iy,x=xx,y=yy,old=coarse.ravel(),first=smaller.ravel(),bed=floor.ravel(),area=wet.ravel())
def curl(a):return np.gradient(a,dx)
def shift(a,i,j,mode=cv2.INTER_LINEAR):return cv2.remap(np.float32(a),np.float32(i),np.float32(j),mode,borderMode=cv2.BORDER_REPLICATE)
def transport(a,u,v):
 x,y=I-u,J-v
 first=shift(a,x,y)
 error=a-shift(first,I+u,J+v)
 estimate=first+.442*error
 small=shift(cv2.erode(a,None),x,y,cv2.INTER_NEAREST)
 large=shift(cv2.dilate(a,None),x,y,cv2.INTER_NEAREST)
 return np.clip(estimate,small,large)
def build(folder,k):
 src=D/'store'/k
 target=D/folder
 target.mkdir(exist_ok=True)
 out=target/'sea'
 out.mkdir(exist_ok=True)
 film=target/'maps'
 film.mkdir(exist_ok=True)
 rng=np.random.default_rng(716809)
 def speck(s):
  q=blur(np.float32(rng.standard_normal(z.shape)),s)
  return q/np.std(q)
 t0=time.monotonic()
 fine0,warp,stain,cross,p,high,lumps,flecks=map(speck,(.542,2.488,5.281,1.118,3.569,.997,1.57,.682))
 crack=crop(.484+.253*stain+.147*fine0)
 old=np.load(src/'current-073.npy').astype('f')
 water=curve(old[0],.0,.036)
 carriers=np.stack([water*.19,water*.09,.142*warp+.736*lumps],axis=-1)
 yrock,xrock=curl(blur(np.minimum(z,2.68),1.273))
 slope=np.hypot(xrock,yrock)
 slope0=np.maximum(.019,slope)
 nx=xrock/slope0;ny=yrock/slope0
 face=curve(slope,.138,1.438)
 crevice=blur(cover,1.693)
 shadow=curve(rocks,.216,.003)*curve(blur(cover,2.153),.063,.329)
 # Film wetness lasts much longer than the local spray. Angular
 # surfaces retain water in the creases between individual stones.
 sheen=np.float32(1.-curve(z,1.128+.173*crack,1.729+.122*warp))
 strand=np.zeros_like(z)
 curtain=np.zeros_like(z)
 front=np.zeros_like(z)
 spray=[]
 mask=(strength>.83)&(Y>-30.32)&(Y<-26.24)&(X>-61.026)&(X<-42.26)
 def ref(f):return linked(f)
 early=ref(-2)
 for f in range(-72,291):
  h,u,v=np.load(src/('current%+04d.npy'%f)).astype('f')
  pores,drip=np.load(src/('retained%+04d.npy'%f)).astype('f')
  t=(f-57.)/24.
  v0=old[2];u0=old[1];h0=old[0]
  rise=(h-h0)*24.
  old=(h,u,v)
  short=curve(h,.0005,.034)
  wet=curve(h,.0,.008)
  full=curve(h,.082,.242)
  shallow=1.-curve(h,.011,.387)
  draw=curve(h,.149,.013)
  eta=h+z
  speed=np.hypot(u,v)
  sy,sx=curl(blur(u,.937))
  py,px=curl(blur(v,.937))
  vort=px-sy
  compression=-sx-py
  # Compensate for the dry side of a bank when taking derivatives.
  den=blur(short,1.261)
  phase=blur(short*eta,1.261)/np.maximum(den,.001)
  mx,my=curl(phase)
  steep=np.hypot(mx,my)*curve(den,.156,.834)
  random01=.864*np.sin(3.736*t)*high+.669*np.cos(3.736*t)*warp+.166*stain
  fluxnoise=shift(flecks,I-.93*t/dx,J-.83*t/dx)
  turbulence=curve(abs(vort),.406,4.986)*curve(speed,.243,1.713)
  twist=.384*random01+.193*vort+.217*fluxnoise+.201*lumps
  ey,ex=np.gradient(blur(twist,1.096))
  trailx=(u+u0)*.5+.182*ey*(.34+turbulence)
  traily=(v+v0)*.5-.182*ex*(.34+turbulence)
  air,tip,grain=np.moveaxis(transport(carriers,trailx/(24.*dx),traily/(24.*dx)),2,0)
  # Oblique flow strikes a ledge. Read the incident velocity 22 cm
  # upstream so a stopped cell at the wall can still make spray.
  before=shift(np.dstack((h,u,v)),I-3.451*nx,J-3.451*ny)
  normal=before[:,:,1]*nx+before[:,:,2]*ny
  hit=curve(normal,.183,1.145)*curve(before[:,:,0],.027,.315)*face
  touch=curve(den,.12,.62)*curve(h,.0003,.018)
  surge=curve(rise,.034,.871)
  shock=hit*touch*(.147+.836*surge)*curve(h,.622,.162)
  cliff=curve(steep,.123,.584)*surge*curve(speed,.329,1.293)
  impinging=curve(compression,.843,4.617)*curve(speed,.206,1.068)
  gurgle=curve(drip,.006,.103)*curve(h,.0,.032)
  spin=curve(steep,.082,.716)*curve(speed,.819,1.785)*near(cover)
  foam=crop(.831*shock+.437*cliff+.328*impinging+.214*turbulence+.252*spin+.191*gurgle)*short
  # Keep the heavy leading arc, but let the backwash break into tails.
  foam*=.8+.286*np.tanh(fine0*1.5+grain)
  parent=early if f<=-2 else ref(f)
  incoming=parent[:,:,1]*curve(Y,-27.76,-31.818)*curve(h,.033,.536)
  fade=.9821-.019*draw-.016*curve(compression,-.1,-3.451)
  density=1.-(1.-air*fade)*np.exp(-foam*.929-.047*incoming)
  # Fresh air around an inverted crest vents before the bigger wake.
  live=crop(1.-(1.-.743*tip)*np.exp(-foam*1.111))
  light=curve(normal,.174,.977)*face*surge
  wash=crop(density+.071*light*short+.0643*shadow*curve(speed,.332,1.483))
  grain=np.clip(.908*grain+.135*(random01+cross)+.117*twist,-2.128,2.128)
  wash*=.55+.45*wet;live*=.338+.662*wet
  carriers=np.float32(np.dstack((wash,live,grain*wet+cross*(1.-wet))))
  # Keep track of the recent elevation reached by the wash at each
  # stone. Then the catch line creeps down the rock long after contact.
  part=blur(np.maximum(0.,short),2.319)
  height=blur(eta*short,2.319)/np.maximum(part,.008)
  height=height*curve(part,.021,.281)
  jet=blur(shock,.84)*curve(den,.014,.437)
  carry=curve(pores,.0,.088)
  bead=height+carry*.022+.292*jet+.033*light
  # Store the height, not the depth, for the wall material. Record a
  # little of the wet season just before the film starts to avoid a cue.
  front=np.maximum(bead,front-(.0045+.0067*crack))
  film0=crop(.521*curve(front-z,-.088,.128)+.497*carry)
  sheen=np.maximum(sheen*(.983+.0112*crack),film0)
  strand=np.maximum(.825*strand,curve(rise,-.043,-.47)*wash*draw*wet)
  curtain=np.maximum(.593*curtain,jet)
  if f<-2:continue
  # Follow the slope through ankle-deep water, close off overhangs
  # and interpolate smoothly under the dry bodies of protruding rocks.
  nearrock=blur(short,1.638)
  lifted=blur(short*eta,1.638)/np.maximum(.0003,nearrock)
  skin0=eta+curve(rocks,.032,.31)*curve(nearrock,.019,.41)*(lifted-eta)
  on=curve(h,.0002,.008)
  under=np.minimum(terrain-.023,skin0-.02)
  skin0=under+(skin0-under)*on
  cap=(.012*grain+.011*twist+.013*warp)*short
  freedom=curve(h,.017,.146)
  # Return steep fronts to the open surface only on the wet side.
  crown=curtain*(.093+.043*grain)+live*(.039+.022*random01)
  rough=np.clip(cap+.0085*fine0*draw,-.063,.059)
  zsea=skin0+rough*on+crown*short
  wobble=parent[:,:,0]-blur(parent[:,:,0],3.715)
  zsea+=np.clip(wobble,-.11,.11)*.694*full
  # Flatten any spike near a rock which is visible because of the
  # unresolved difference between two neighbouring survey vertices.
  zsea=np.minimum(zsea,np.maximum(.782,1.1+height)+.081)
  pigment=crop(wash*(.982+.228*grain+.123*cross+.178*random01)+.216*live)
  pigment=crop(pigment*short+.461*strand*(1.-short))
  scatter=crop(live+.175*turbulence*short+.223*curtain)
  # New surface shares every peripheral vertex with the two originals.
  new=np.dstack([zsea,pigment,scatter,sheen])
  result=np.float16(parent+strength[:,:,None]*(new-parent))
  assert np.isfinite(result).all() and np.max(abs(result[:-1:3,0,:]-parent[:-1:3,0,:]))==0.
  np.save(out/('r%+04d.npy'%f),result)
  # Keep a narrow second sheet for the wet flank of each intertidal
  # stone. Fill holes from the wet perimeter, then let water run down.
  bank=np.s_[147:264,96:556]
  wall=blur(short,3.778)
  level=blur(short*eta,3.778)/np.maximum(wall,.0004)
  slug=curve(wall,.007,.143)
  amplitude=np.minimum(2.38,np.maximum(front,(level+.108*blur(live,1.24)+.087*curtain)*slug))
  # Dark traces linger past the impact. Dense froth drains first.
  if f==-2:reach=np.zeros_like(z)
  reach=np.maximum(reach-(.0046+.00276*crack),amplitude)
  thinfilm=np.stack([reach[bank],level[bank]*slug[bank],blur(live*short,.818)[bank],np.clip(sheen[bank]+.33*draw[bank]*carry[bank],0.,1.)],axis=2)
  np.save(out/('b%+04d.npy'%f),np.float16(thinfilm))
  # Record isolated bursts in the wet crest near each impact. Reject
  # dry oblique contacts and neighbouring samples from the same front.
  pulse=(shock*.692+spin*.121+.478*cliff)*(.541+.459*surge)*strength*wet
  local=cv2.dilate(pulse,np.ones((5,5),'B'))
  selected=np.nonzero((pulse==local)&(pulse>.061)&(eta<2.04)&mask)
  def pick(*data):return np.stack([x[selected] for x in data],1)
  if len(selected[0]):
   zq=result[:,:,0]
   pulse0=pick(X,Y,zq,u,v,nx,ny,normal,rise,h,pulse)
   spray.append(np.c_[np.float32(np.full(len(pulse0),f)),pulse0])
  if f==1:
   pkg=shell()
   pkg['p']=np.stack((X,Y,result[:,:,0]),axis=-1).reshape(-1,3)
   np.savez(film/'shell.npz',**pkg)
  if f%18==0:
   q=mask&(h>.04)
   print(f,'air 5/50/95',np.percentile(pigment[q],[5,50,95]).round(3),'wave',np.round(np.percentile(zsea[q],[2,50,99]),3),'bursts',len(selected[0]),round(time.monotonic()-t0,2),flush=True)
 a=np.concatenate(spray)
 print('Emission',len(a),'speed',np.round(np.percentile(a[:,8],[10,50,90]),3),flush=True)
 np.save(target/'pulse.npy',a)
def near(a):return .921*blur(a,1.436)+.079
if __name__=='__main__':build(*sys.argv[1:])
