"""White water and short-crested chop. All dimensions in metres.
The long waves come from the finite volume solve. At shorter wavelengths
the dispersive skin of the surface is a pair of independent directional
spectra. Use the shallow-water velocity, not the crest velocity, to move
the sheet of bubbles pushed back into the cove by each successive surge.
"""
from surge import *
import time,sys
from scipy.fft import rfftfreq,fftfreq,irfft2
import cv2
cv2.setNumThreads(1)
A=S/'sheet';A.mkdir(exist_ok=True)
# 21 columns, fourteen rows. Four handles are enough for the shutter.
START=382
W=752;H=1112
pitch=.18975
bx=-116.98
by=-79.65
nx0=591;ny0=973
def extend(n,scale=pitch):
 s=np.arange(1,n+1,dtype='f')
 return scale*s/(1.-s/(n+.321))**1.069
eastmax=bx+pitch*(nx0-1)
x=np.r_[bx-extend(W-nx0-19)[::-1],bx+pitch*np.arange(nx0,dtype='f'),eastmax+extend(19)]
y=np.r_[by+pitch*np.arange(ny0,dtype='f'),by+(ny0-1)*pitch+extend(H-ny0)]
xx,yy=np.meshgrid(x,y)
assert xx.shape==(H,W)
N=(slice(0,1070),slice(61,733))
X=xx[N];Y=yy[N]
xi=(X-u0[0])/dx;yi=(Y-v0[0])/dx
ix=int(xi.min())-3 if xi.min()>=3 else 0
iy=int(yi.min())-3
xi=np.ascontiguousarray(xi-ix);yi=np.ascontiguousarray(yi-iy)
jj=Y[:,0];ii=X[0]
maps=cv2.convertMaps(xi,yi,cv2.CV_16SC2)
dx1=np.gradient(ii);dy1=np.gradient(jj)
dy0=np.gradient(y);dx0=np.gradient(x)
wx,wy=np.meshgrid(dx1,dy1)
D=np.maximum(dy0[:,None],dx0[None,:])
I,J=np.meshgrid(np.arange(xi.shape[1],dtype='f'),np.arange(yi.shape[0],dtype='f'))
near=ease(X,-145.5,-118.)*ease(Y,139.,109.)*ease(X,-6.3,-13.)
wet=near>.411
def blur(field,sig):return cv2.GaussianBlur(field,(0,0),sig)
def map2(src,mp=maps):return cv2.remap(src,*mp,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def surface(i):return map2(read(i)[iy:,ix:,:].astype('f'))
silt=map2(bed[iy:,ix:])
def rng(n):return np.random.default_rng(3652+n)
def plane(k,s,t):
 # Normalized, asymmetric broad spreading spectra.
 g=rng(k);height,width=t
 all_freq=2.*np.pi
 kx=all_freq*rfftfreq(width,s).astype('f')[None,:]
 ky=all_freq*fftfreq(height,s).astype('f')[:,None]
 f=np.maximum(np.sqrt(kx**2+ky**2),.0001)
 theta=np.arctan2(ky,kx)
 length=all_freq/f
 def b(peak,width,dir,spread):
  return np.exp(-.5*((np.log(length/peak)/width)**2+((theta-dir)/spread)**2))
 spectrum={
  0:b(8.32,.57,-.406,.432)+.41*b(7.23,.51,.712,.542)+.189*b(11.3,.422,-1.28,.382),
  1:b(2.47,.484,-.505,.55)+.45*b(2.79,.516,.624,.582)+.147*b(2.56,.35,.903,.79),
  2:b(.897,.35,-.33,.61)+.544*b(.91,.243,-.84,.62)+.614*b(1.05,.35,.717,.617)
 }[k]*ease(length,2.4*s,3.496*s)
 phase=(g.normal(size=f.shape)+1j*g.normal(size=f.shape)).astype('complex64')
 omega=-np.sqrt(G*f)*g.choice(np.float32([1.,-1.]),p=[.821,.179],size=f.shape)
 h0=phase*np.sqrt(spectrum)/f
 rms=np.std(irfft2(h0))
 h0*=1./rms
 UV=cv2.convertMaps(np.ascontiguousarray(xx/s),np.ascontiguousarray(yy/s),cv2.CV_16SC2)
 def wave(sec):
  psi=h0*np.exp(1j*omega*sec)
  elev=irfft2(psi)
  return cv2.remap(elev,*UV,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
 return wave
def seam():
 # Suppress residual long waves smoothly as the angular extent falls below
 # the resolution of the ring. Keep their leading terms out past the bay.
 pack=np.load(S/'wave.npy')
 sel=np.ones(xx.shape,'?');sel[N]=near<.99999
 sub=np.nonzero(sel)
 rx=xx[sub];ry=yy[sub];delta=D[sub]
 omega=pack[:,2].copy()
 basis=[]
 for kx,ky,w,a,phi in pack:
  e=(rx*kx+ry*ky+phi).astype('f')
  length=2.*np.pi/np.hypot(kx,ky)
  basis.extend([np.float32(a*ease(delta,length/2.24,length/6.5))*fn(e) for fn in [np.cos,np.sin]])
 kernel=np.stack(basis)
 def eval0(sec):
  sky=np.full_like(xx,level)
  weights=np.stack((np.cos(omega*sec),np.sin(omega*sec)),axis=1).ravel()
  sky[sub]+=weights@kernel
  return sky
 return eval0
# Sharp, passively advected foam at low concentration. The inhibitor on
# divergence separates weak films into patches. A fast pool marks active
# aeration in contrast to older foam which settles behind runup.
def bake(start=147,stop=630):
 tic=time.monotonic()
 t0=START-1; first=t0-2
 sea=seam()
 bands=[plane(0,.427,(480,405)),plane(1,.247,(864,560)),plane(2,.1667,(1296,800))]
 gain=ease(D,1.253,.273)
 long=ease(D,3.232,.411)
 short=ease(D,.45,.155)
 density=np.zeros_like(X);hot=density.copy()
 uo=density.copy();vo=density.copy()
 hp=surface(start-1)[:,:,0]
 shoreH=silt+hp
 f=np.histogram(np.clip(silt,0,8))[0]
 # Coherent low-amplitude swirl driven by dissipation near the shore.
 g=rng(100)
 def stochastic(s):
  q=blur(g.standard_normal(X.shape,'f'),s)
  return q/max(1.e-6,np.std(q))
 n1=stochastic(4.1);n2=stochastic(3.6)
 jac=stochastic(11.28);pore=stochastic(.84)
 patch=stochastic(21.732);reef=stochastic(7.25)
 clump=stochastic(2.164);dye=stochastic(1.71)
 shelter=stochastic(16.32)
 shelf=ease(silt,-4.44,-.376)
 carrier=np.zeros_like(X)
 # A spatial warp varying slowly with the swell. Motion of the crest jets
 # is divergent near the rocks and aligned at the leading edge.
 fall=ease(X,-130.,-100.)*ease(Y,135.,98.)
 spraywidth=.068+.142*ease(silt,.112,-.73)
 drift=(jac*.41+n1*.197+.4*reef+.257*clump+.115*pore)
 surge=(shelter*.395+n2*.25+.186*dye+.316*reef)
 mask=ease(silt,-5.412,-2.115)
 refroth=np.zeros_like(X)
 print('Domain',X.shape,'x bounds',X.min(),X.max(),'y',Y.min(),Y.max(),'bed',f,'z(ocean)',xx.min(),yy.max(),flush=True)
 np.savez(A/'grid.npz',x=x,y=y,start=t0)
 for step in range(start,stop+1):
  h,u,v,c=np.moveaxis(surface(step),-1,0)
  t=step/24.
  rise=(h-hp)*24.;hp=h
  weight=ease(h,.007,.111)
  eta=h+silt
  # Continue the wave surface just beyond its edge so it meets each
  # separate photo-scanned stone without a vertical skirt between cells.
  P=weight*eta
  ww=blur(weight,2.693)
  behind=(blur(P,2.693)-level*ww)/np.maximum(ww,.012)+level
  zz=eta*weight+behind*(1.-weight) - 1.42*(1.-ease(ww,.033,.347))*(1.-weight)
  az=blur(zz,.641)
  gy,gx=np.gradient(az)
  slope=np.sqrt((gx/wx)**2+(gy/wy)**2)
  speed=np.sqrt(u**2+v**2)
  openwater=ease(h,.013,.393)
  flow=ease(h,.017,.189)
  front=ease(slope,.111,.538)*ease(rise,.311,2.704)*ease(h,.077,.306)
  push=ease(rise,1.635,5.23)*ease(speed,.831,2.511)*ease(h,.161,.571)
  roll=ease(c,.36,2.717)*ease(h,.137,.43)*ease(rise,-1.612,1.22)
  back=ease(eta,1.14,3.652)*ease(rise,.18,1.671)*ease(c,.926,2.711)*flow
  # Through the throat of the cove each bore flowers into fingers.
  # Fractional aeration is a function of local Froude, the depth, and
  # velocity variance. This discourages solid white bands out to sea.
  rn=np.cos(np.float32(.84*t));sn=np.sin(np.float32(.84*t))
  fr=ease(speed/np.sqrt(G*(.12+h)),.153,.731)
  res=ease(rise,.027,.821)*ease(h,.037,.136)
  breaker=sat(.535+.277*rn*jac+.339*sn*shelter+.459*reef+.291*n1+.29*clump+.18*dye)
  plume=.273+.85*breaker+.17*fr
  em=(.962*front+.743*push+.566*roll+1.231*back)*plume*(.115+.863*mask+.223*fr)
  em+=.248*fr*res*breaker+.136*ease(speed,.667,2.495)*ease(h,.065,.432)*shelf*breaker
  em+=.392*ease(-silt,.661,.02)*ease(h,.025,.198)*ease(c,.241,2.257)*(.443+fr)
  em=em.astype('f')
  # Advect with the midpoint flow between consecutive measurements.
  dvdu=np.gradient(v,axis=1)/wx
  curl=blur(np.gradient(u,axis=0)/wy-dvdu,.98)
  bubble=ease(np.abs(curl),.718,3.56)*flow*ease(speed,.491,2.314)
  psi=(.248*n1*np.cos(np.float32(t*1.763))+.224*n2*np.sin(np.float32(t*1.763))+.216*jac+.078*pore)*(.113+.83*density+.864*hot)
  pdy,pdx=np.gradient(psi)
  uh=.5*(u+uo)+pdy/wy+.056;vh=.5*(v+vo)-pdx/wx-.037
  uo=u;vo=v
  du=uh/(wx*24.);dv=vh/(wy*24.)
  inp=np.dstack((density,hot))
  base=cv2.remap(inp,I-du,J-dv,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
  # Bounded MacCormack update, sharpened only where three stencils agree.
  rev=cv2.remap(base,I+du,J+dv,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
  corrected=base+.418*(inp-rev)
  data=np.maximum(cv2.erode(inp,None),np.minimum(cv2.dilate(inp,None),corrected))
  density=data[:,:,0];hot=data[:,:,1]
  erosion=ease(jac*sn+n1*.647+patch*.811-rn*reef+.43*clump,-.49,1.415)
  decay=.99387+.0023*shelf-.0092*erosion-.011*ease(density,.41,0.)-.012*ease(-c,.024,.41)
  impulse=.318*em+.112*bubble+.062*ease(slope,.224,.542)*flow
  impulse+=.034*ease(h,.765,.058)*ease(h,.01,.068)*(.154+.786*fr+.225*breaker)
  density=1.-(1.-density*decay)*np.exp(-np.minimum(1.3,impulse))
  hot=1.-(1.-hot*.9013)*np.exp(-impulse*1.244)
  density*=.936+.064*ease(h,.0,.036)
  refroth=np.maximum(refroth*.934,ease(h,.005,.096)*ease(h,.729,.247)*(.08+.676*fr+.074*clump+.12*n1))
  edge=blur(refroth,1.126)
  density=np.maximum(density*flow+(1.-flow)*blur(density,1.34),.918*edge)
  hot*=.737+.263*ease(h,.0,.036)
  if step>=first-67:
   # Move breakers with the dispersive chop without moving the bed.
   # Entrainment, surface, and positions for emission take the same map.
   b0,b1,b2=[fn(t) for fn in bands]
   r=blur(hot,5.51)*.656+blur(density,2.312)*.374
   dx2=fall*spraywidth*(.611+r)*(.844*drift+.372*surge*sn+.629*b0[N]+.551*b1[N]+.345*b2[N])
   dy2=fall*spraywidth*(.712+r)*(.797*surge-.426*drift*rn+.446*b1[N]-.091*b2[N]-.182*b0[N])
   active=(em>.325)&(near>.729)&(h>.095)&(az>-.027)
   frame=step-t0
   # Locations and velocities retained solely for the ballistic spray pass.
   good=active
   samples=(I,J,X-dx2,Y-dy2,az+.093*b0[N]+.037*b1[N]+.017*b2[N],h,u,v,rise,speed,c,em,gx/wx,gy/wy)
   src=np.stack([q[good] for q in samples],axis=-1).astype('f')
   np.save(A/('seed%+04d.npy'%frame),src)
  if step>=first:
   frame=step-t0
   # Long swell + shallow-water amplification + short, dispersive groups.
   outer=sea(t+V)
   skin=np.zeros_like(xx)
   remap=cv2.convertMaps(I+dx2/wx,J+dy2/wy,cv2.CV_16SC2)
   skin[N]=map2(blur(hot,.55),remap)*near
   film=np.zeros_like(xx)
   var=(.163*b0[N]+.114*b1[N]+.102*b2[N]+.071*clump+.124*rn*reef+.165*sn*dye)
   whiten=sat(density+(density*(1.-density)*2.45)*var+.132*edge)
   film[N]=map2(whiten,remap)*near
   shade=np.ones_like(xx)
   shade[N]=1.-(1.-(.136+.864*ease(h,.012,2.046)))*near
   flat=map2(az,remap)
   outer[N]+=near*(flat-outer[N])
   shallows=np.zeros_like(xx)
   shallows[N]=ease(map2(h,remap),1.137,.06)*near
   skew=.0533*(b0*b0-1.)
   cap=(.113*(b0+skew)*long+.0447*b1*gain+.0213*b2*short)
   dist=(.037*b1+.059*b2+.014*(b2**2-1.))*skin
   outer+=(.184+.823*shade)*cap+dist+.107*skin
   # Taper the far waves, yet preserve texture near the horizon by means
   # of the shader bump normal and calibrated distance roughness.
   film*=1.-.085*ease(shade,.2,.95)
   spray=ease(b1+.452*b2+.164*b0,2.061,3.927)*ease(b0,.17,2.1)*ease(outer,1.11,1.9)*long
   film+=spray*.71*(1.-film)
   skin+=spray*.482*(1.-skin)
   cube=np.stack((outer,film,skin,shallows),-1)
   if not np.isfinite(cube).all():raise ValueError('bad surface')
   np.save(A/('sea%+04d.npy'%frame),cube.astype('f2'))
   if frame in [-2,1,48,69,128,146,184,244,288]:
    c0=film+.148*skin
    p=np.uint8(sat(c0[::-1])*255)
    cv2.imwrite(str(A/f'foam{frame:04d}.png'),p)
  if (step==start or step%24==0):
   print('time %4d frame %+4d foam>0.56 %.3f >0.29 %.3f live>0.5 %.3f p95 %.3f crest samples %d elapsed %.1f'%(step,step-t0,(density[wet]>.56).mean(),(density[wet]>.29).mean(),(hot[wet]>.5).mean(),np.quantile(density[wet],.95),np.count_nonzero(em>.417),time.monotonic()-tic),flush=True)
if __name__=='__main__':bake(*map(int,sys.argv[1:]))
