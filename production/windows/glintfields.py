"""A pair of spectral slope fields for the water seen under the boom.

Each field uses a separate physical span and angular spectrum. Spatial bands
wrap, times are not looped. The edge pixels overlap for bilinear filtering.
"""
from pathlib import Path
import time,json,hashlib
import numpy as np
from scipy.fft import irfft2,rfftfreq,fftfreq
import OpenEXR
folder=Path(__file__).resolve().parent/'ground'/'reef'/'wind'
N=416
SIZE=N+4
span=(12.94,3.81)
shape=(18,16)
def capillary(index):
 rng=np.random.default_rng(570011+375*index)
 kx=2*np.pi*rfftfreq(N,span[index]/N).astype('f')[None,:]
 ky=2*np.pi*fftfreq(N,span[index]/N).astype('f')[:,None]
 k=np.maximum(.00001,np.hypot(kx,ky))
 theta=np.arctan2(ky,kx)
 lam=2.*np.pi/k
 def waveband(wl,breadth,centre,sigma):
  return np.exp(-.5*((np.log(lam/wl)/breadth)**2+((theta-centre)/sigma)**2))
 # The resolved surface includes the short gravity-wave band close to 1 m.
 # A reflected side-lobe runs across the cliff face. The smaller band is
 # broader with a second peak associated with the wind.
 if index==0:
  density=(waveband(.376,.434,-.549,.413)+.642*waveband(.281,.431,.574,.497)
     +.246*waveband(.519,.531,-1.341,.497)+.258*waveband(.192,.54,-.284,.314))
  high=.82;low=.109
  scale=.144
 else:
  density=(waveband(.098,.533,-.483,.471)+.619*waveband(.082,.498,.744,.56)
     +.414*waveband(.064,.548,-1.116,.544)+.281*waveband(.107,.54,-.09,.387))
  high=.226;low=.037
  scale=.088
 rng_phase=(rng.normal(size=k.shape)+1j*rng.normal(size=k.shape)).astype('complex64')
 window=np.clip((lam-low)/(low*.57),0.,1.)*np.clip((high-lam)/(.25*high),0.,1.)
 spectrum=np.sqrt(density)*window/(k*k)
 # The real part is represented by a half spectrum. Suppress the two
 # axis columns to keep the reflected field Hermitian through all times.
 spectrum[:,0]=spectrum[:,-1]=0.
 sea=rng_phase*spectrum
 flip=(rng.random(size=k.shape)<(.842 if index==0 else .731)).astype('f')*2.-1.
 omega=flip*np.sqrt(9.81*k+.0728/1025.*k*k*k)+.128*kx-.061*ky
 # Take account of shutter integration for short periods. Beyond the
 # temporal Nyquist limit let the BRDF carry the sub-frame roughness.
 blur=np.sinc(omega*.238/(2.*np.pi*24.))
 omega=np.float32(omega)
 sea*=np.float32(blur*np.clip((74.7-abs(omega))/11.,0.,1.))
 slope=sea*1j
 sigma=np.sqrt(np.var(irfft2(slope*kx))+np.var(irfft2(slope*ky)))
 slope*=scale/sigma
 print('Band',index,'wavelength',low,high,'nominal RMS slope',scale,'height',irfft2(sea*(scale/sigma)).std(),flush=True)
 # Weak wave asymmetry from the local orbital compression.
 def step(f):
  z=slope*np.exp(-1j*omega*((f-1)/24.))
  sx=irfft2(z*kx);sy=irfft2(z*ky)
  cc=irfft2(-1j*z*k)
  gain=1./np.maximum(.61,1.-.589*cc)
  return np.stack([sx*gain,sy*gain],axis=-1)
 return step
def generate():
 folder.mkdir(exist_ok=True,parents=True)
 wav=list(map(capillary,(0,1)))
 nx,ny=shape
 grid=np.zeros((ny*SIZE,nx*SIZE,4),'f2')
 tic=time.monotonic();prev=None
 for t in range(288):
  coarse,fine=[x(t+1) for x in wav]
  # Interleave two independent vector fields. Store signed component
  # values directly, bypassing all display transforms and alpha handling.
  slopes=np.concatenate([coarse,fine],axis=-1)
  values=np.pad(slopes,((2,2),(2,2),(0,0)),mode='wrap')
  j,i=divmod(t,nx)
  grid[j*SIZE:(j+1)*SIZE,i*SIZE:(i+1)*SIZE]=values
  if t%48==0:print(t,'rms',slopes.std((0,1)).round(4),'diff',round(float((slopes-prev).std()),4) if prev is not None else 0,round(time.monotonic()-tic,3),flush=True)
  prev=slopes
 assert np.max(np.abs(grid))<1.83
 assert np.isfinite(grid).all()
 fn=folder/'Wind-slope.exr'
 desc={k:np.ascontiguousarray(grid[::-1,:,i]) for i,k in enumerate('RGBA')}
 f=OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION},desc)
 f.write(str(fn))
 z=OpenEXR.File(str(fn)).channels()['RGBA'].pixels
 assert np.array_equal(z[::-1],grid)
 h=dict(size=fn.stat().st_size,sha256=hashlib.sha256(fn.read_bytes()).hexdigest(),grid=shape,period=span,edge=2,tile=N,shape=list(grid.shape))
 (folder/'wind.json').write_text(json.dumps(h,indent=1))
 print(h,time.monotonic()-tic,flush=True)
if __name__=='__main__':generate()
