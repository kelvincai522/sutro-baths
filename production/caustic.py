"""Concentrations of refracted sunlight through a periodic realization of a rippled pool."""
import numpy as np, cv2,math
from pathlib import Path
cv2.setNumThreads(4); rng=np.random.default_rng(477)
N=2048; L=5.72
for index in range(3):
 xx,yy=np.meshgrid(np.fft.fftfreq(N)*N,np.fft.fftfreq(N)*N)
 f=np.hypot(xx,yy);base=rng.normal(size=(N,N))
 fft=np.fft.rfft2(base)
 k=f[:,:N//2+1]
 spec=np.exp(-np.square(k/31))*np.square(k/(k+4.5))/(k+.01)**2.52
 spec[k<4]=0
 a=np.fft.irfft2(fft*spec)
 h=a/a.std()*.0068
 ax,ay=[(np.roll(h,-1,i)-np.roll(h,1,i))*N/(2*L) for i in range(2)]
 rr=np.sqrt(ax*ax+ay*ay+1)
 nx,ny,nz=ax/rr,ay/rr,1/rr
 ix,iy,iz=-.6947,-.362,.621
 eta=.75
 sca=ix*nx+iy*ny+iz*nz
 term=eta*sca-np.sqrt(1-eta*eta*(1-sca**2))
 sx=(eta*ix-term*nx)/(eta*iz-term*nz);sy=(eta*iy-term*ny)/(eta*iz-term*nz)
 illum=np.zeros((N,N),np.float32)
 for j in range(7):
  d=(1.24+.14*index+h)
  xx2=(np.int32(xx+N*2+(.5+rng.normal(0,.00187)+sx*d)*N/L))%N
  yy2=(np.int32(yy+N*2+(.5+rng.normal(0,.00187)+sy*d)*N/L))%N
  illum+=np.bincount((xx2+N*yy2).ravel(),minlength=N*N).reshape(N,N)
 blur=cv2.GaussianBlur(np.pad(illum,16,mode='wrap'),(0,0),1.72)[16:-16,16:-16]
 out=blur/blur.mean()
 print(np.percentile(out,[1,20,50,90,98,99.9]))
 cv2.imwrite('art/focus%d.png'%index,np.uint16(np.clip(out*6750,0,65535)))
 cv2.imwrite('previews/focus%d.jpg'%index,cv2.resize(np.uint8(np.clip(out*73,0,255)),(600,600),interpolation=cv2.INTER_AREA))
