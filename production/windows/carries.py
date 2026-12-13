"""Surf remnants between Flag Rock, the beach and the western windows.
Stretch and disperse the bubbles with measured velocity in the wave tank.
All fields in metres, seconds and fractional cover.
"""
from pathlib import Path
import json,time,hashlib
import cv2,OpenEXR
import numpy as np
cv2.setNumThreads(1)
root=Path(__file__).resolve().parent/'ground'/'reef'
folder=root/'wind'
H,W=904,528
pitch=.11875
left,bottom=-77.44,-56.03
dt=1./24.
xx,yy=np.meshgrid(np.arange(W,dtype='f'),np.arange(H,dtype='f'))
X,Y=left+(xx+.5)*pitch,bottom+(yy+.5)*pitch
# Native shallow-water finite-volume cell centres.
u=(X+150.)/.15625-.5
v=(Y+90.)/.15625-.5
ax,ay=int(u.min())-3,int(v.min())-3
bx,by=int(u.max())+5,int(v.max())+5
maps=cv2.convertMaps(u-ax,v-ay,cv2.CV_16SC2)
def map2(a):
 return cv2.remap(np.ascontiguousarray(a[ay:by,ax:bx],dtype='f'),*maps,cv2.INTER_LINEAR)
def step(i):
 return map2(np.memmap(root/'buf'/('%04d.fp16'%i),dtype='f2',mode='r',shape=(1792,1024,4)))
def blur(a,s):return cv2.GaussianBlur(a,(0,0),s)
def smooth(z,a,b):
 y=np.clip((z-a)/(b-a),0.,1.)
 return y*y*(3.-2.*y)
def back(a,u,v):return cv2.remap(a,np.float32(u),np.float32(v),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def carry():
 # Slope, convergence and overturning determine the rate at which new
 # threads are born. Use the actual ebb current in the lee of the rock.
 bed=map2(np.load(root/'bed.npz')['z'])
 tic=time.monotonic()
 foam=np.zeros_like(X)
 disp=np.zeros((*X.shape,2),'f')
 first=167
 h0,x0,y0,_=np.moveaxis(step(first-1),-1,0)
 rng=np.random.default_rng(300172)
 def wild(s):
  a=blur(rng.standard_normal(X.shape,'f'),s)
  return a/a.std()
 ring=wild(3.51)
 worm=wild(1.473)
 curl=wild(7.85)
 wide=wild(16.6)
 perlin=wild(4.82)
 cw=wild(.778)
 vol=np.zeros((16*H,18*W,3),'f2')
 for i in range(first,626):
  f=i-337
  t=np.float32(i*dt)
  h,u,v,crest=np.moveaxis(step(i),-1,0)
  wet=smooth(h,.021,.294)
  flow=smooth(h,.097,.63)
  eta=bed+h
  rising=(h-h0)/dt
  a1,a2=np.gradient(blur(eta,.791),pitch)
  gradient=np.hypot(a1,a2)
  speed=np.hypot(u,v)
  vx=np.gradient(v,axis=1)/pitch;uy=np.gradient(u,axis=0)/pitch
  rot=blur(vx-uy,1.47)
  convergence=-blur((np.gradient(u,axis=1)+np.gradient(v,axis=0))/pitch,.951)
  # A hierarchy of evolving rotational eddies under the wind streaks.
  # Add the curl of one smooth potential to avoid a spurious source.
  potential=(ring*(.067*np.sin(t*1.31)+.032)+worm*.029*np.cos(t*1.119)+curl*.116*np.sin(t*.706)+.0193*cw*np.cos(t*1.713))
  dy,dx=np.gradient(potential,pitch)
  disturb=(.34+.341*smooth(abs(rot),.12,1.68)+.22*smooth(speed,.2,1.9))*wet
  U=.5*(u+x0)+dy*disturb+.153*wet
  V=.5*(v+y0)-dx*disturb-.097*wet
  x0=u;y0=v;h0=h
  X0=xx-(U*dt/pitch);Y0=yy-(V*dt/pitch)
  df=back(foam,X0,Y0)
  bound=back(df,xx+(U*dt/pitch),yy+(V*dt/pitch))
  correct=df+.463*(foam-bound)
  adv=np.minimum(cv2.dilate(foam,None),np.maximum(cv2.erode(foam,None),correct))
  disp=back(disp,X0,Y0)*.954
  disp[:,:,0]+=U*dt;disp[:,:,1]+=V*dt
  disp=blur(disp,.408)
  disp*=wet[:,:,None]
  # The moving slip field is also the coordinate transform for the finer
  # lace in the shader. Keep it smooth across the sub-frame footprint.
  # Form small bubbles in ropes of converging backwash and stretched foam
  # left well after the sheet of bright white water has broken apart.
  roil=smooth(abs(rot),.214,1.89)*smooth(speed,.216,1.75)
  down=smooth(convergence,.103,1.64)
  arriving=smooth(gradient,.074,.338)*smooth(rising,.144,1.36)
  broken=smooth(crest,.087,1.154)*smooth(gradient,.041,.288)
  driftx=np.ascontiguousarray((xx*.837-1.28*t)%W)
  drifty=np.ascontiguousarray((yy*1.781+.776*t)%H)
  gust=cv2.remap(perlin,driftx,drifty,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
  # Turbulence within a broad region is intermittent. The wind component
  # is elongated and torn across the direction of the swell.
  hot=.457*arriving+.155*broken+.187*roil+.046*down
  breeze=smooth(.83*gust+.53*wide+.312*ring,.694,1.976)*smooth(convergence+gradient,.021,.538)
  veil=smooth(foam,.022,.48)*down
  exposure=smooth(speed,.089,.657)
  birth=(.139*hot+.0061*breeze*(.76+exposure)+.0076*veil)*wet
  decay=.9856-.0138*smooth(adv,.298,.029)-.009*smooth(-rising,.36,1.52)
  core=adv*decay*(.738+.262*wet)
  foam=1.-(1.-core)*np.exp(-birth)
  foam*=.996+.008*smooth(convergence,-.53,.17)
  foam=np.float32(foam.clip(0.,1.))
  if f>0:
   r,col=divmod(f-1,18)
   dest=vol[r*H:(r+1)*H,col*W:(col+1)*W]
   # Quantization is much finer than the pressure and spatial solve.
   dest[:,:,0]=np.round(foam*2048.)/2048.
   dest[:,:,1:]=np.round(disp*1704.)/1704.
  if f in (1,44,86,103,125,198,218,256,270,288):
   sel=(h>.139)&(X>-67)&(X<-23.)&(Y>-51.)&(Y<42.)
   print(f,'coverage',np.round(np.quantile(foam[sel],[.1,.25,.5,.75,.91]),3),'drift',np.quantile(np.abs(disp[sel]),.99),'s',round(time.monotonic()-tic,2),flush=True)
   cv2.imwrite(str(folder/('bands-%04d.jpg'%f)),np.uint8(np.clip(foam[::-1]*772,0,255)),[1,95])
 assert np.all(np.isfinite(vol))
 fn=folder/'Spume.exr'
 c={k:np.ascontiguousarray(vol[::-1,:,j]) for j,k in enumerate('RGB')}
 fp=OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION},c)
 fp.write(str(fn))
 del fp,c
 r=OpenEXR.File(str(fn)).channels()['RGB'].pixels
 assert np.array_equal(vol,r[::-1])
 info=dict(grid=(18,16),span=[W,H],resolution=pitch,shape=list(vol.shape),mins=[left,bottom],size=fn.stat().st_size,sha256=hashlib.sha256(fn.read_bytes()).hexdigest())
 (folder/'spume.json').write_text(json.dumps(info,indent=1))
 print(info,time.monotonic()-tic,flush=True)
if __name__=='__main__':carry()
