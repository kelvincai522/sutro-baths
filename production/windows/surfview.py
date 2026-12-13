from pathlib import Path
import cv2,numpy as np
from seabed import S,nx,ny,dx,level,u0,v0,norm,ease
from PIL import Image,ImageDraw
bed=np.load(S/'bed.npz')['z']
def read(i):
 data=np.fromfile(S/'buf'/('%04d.fp16'%i),'f2').reshape((ny,nx,4))
 assert np.all(np.isfinite(data))
 return data.astype('f')
def inspect(i):
 a=read(i)
 h,u,v,c=a.transpose(2,0,1)
 z=h+bed
 v2=np.sqrt(u*u+v*v)
 wet=h>.013
 coast=wet&(u0[None,:]>-95.)&(v0[:,None]<118.)&(v0[:,None]>-61.)
 high=lambda t:np.round(np.percentile(t[coast],[0,15,50,80,90,95,98,99.5,99.9,100]),3)
 dy,dxo=np.gradient(z,dx)
 slope=np.hypot(dxo,dy)
 print('time',19+i/12,'Level',high(z),'Flow',high(v2),'Slope',high(slope),'Comp',high(c),flush=True)
 c1=np.where(wet,.275+.177*(z-level)+.088*dy+.118*dxo,.13+.071*bed)
 c2=np.where(wet,.407+.191*(z-level)+.114*dy+.181*dxo,.103+.065*bed)
 c3=np.where(wet,.592+.195*(z-level)+.169*dy+.201*dxo,.067+.043*bed)
 mix=lambda x,y,f:x+(y-x)*f
 white=ease(c,.566,2.97)*ease(h,.04,.617)
 out=np.uint8(np.clip(mix(np.stack((c1,c2,c3),-1),1.,white[...,None]),0.,1.)*255)
 pil=Image.fromarray(out[::-1])
 pil.thumbnail((665,920))
 pil.save(S/('map%03d.jpg'%i),quality=96)
if __name__=='__main__':
 for i in (36,87,132,175,233,295,315):inspect(i)
