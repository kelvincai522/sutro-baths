"""Pressures from the fitted Swan body. Coordinates in metres, at 96 poses/second."""
from pathlib import Path
import sys,os,json
import numpy as np
from scipy.interpolate import CubicSpline
here=Path(__file__).resolve().parent
root=here.parent
sys.path[:0]=[str(root),str(here)]
from whitecap.tank import H,B,ensure,G,Body,Skin as Base
from slowpull import Z
class Swan(Base):
 def __init__(self,factor):
  src=self.src=np.load(here/'measure444.npz')
  self.f=src['f']
  self.n=len(self.f);self.stride=.25
  self.first=True
  assert np.max(abs(np.diff(self.f)-self.stride))<1.e-5
  body=Body(src)
  old=json.loads((root/'data'/'wave_high'/'domain.json').read_text())
  self.c=tuple(old['origin']);self.az=old['angle']
  g=Z(np.rad2deg(self.az))
  self.p=np.ascontiguousarray((src['p']-np.float32([*self.c,0.]))@g,np.float32)
  self.u=np.ascontiguousarray(np.gradient(self.p,1./96.,axis=0),'f')
  caps=H.body_proxy(body,self.c,self.az)
  caps[...,3]*=.888
  self.proxy=CubicSpline((self.f-1.)/24.,caps)
  self.inc=old['dx']/factor
  dx=self.inc
  nx,ny,_=old['shape']
  ax=old['x0']+dx*3.
  self.meta={k:old[k] for k in ('origin','angle','start','end')}
  self.meta['area']=[ax,ax+nx*old['dx']+(.7924 if factor==2. else .95088)-8.01*dx,(ny*old['dx']-8.01*dx)*.5,1.859,2.159]
  assert nx*factor%8==ny*factor%8==0
  assert self.meta['start']+1>=self.f[0] and self.meta['end']+1<=self.f[-1]
  active=self.p[...,2]<.35
  sp=np.linalg.norm(self.u[active],axis=-1)
  hit=np.where(self.p[:,:,2].min(1)<0.)[0][0]
  print('Contact',self.meta,'b.s',body.s,'first water',self.f[hit],flush=True)
  print('Position envelope',self.p[active].min(0),self.p[active].max(0),'max speed',sp.max(),flush=True)
  assert self.p[active].min(0)[2]>-1.81 and 841.75<=self.f[hit]<=842.25
  np.savez(here/'high.npz',bodyM=src['mat'],bodyT=src['idx'])
  np.savez(here/'high_solid.npz',f=self.f,p=src['p'],joints=src['arm'][...,-1],rot=src['arm'][...,:3],sk=src['sk'])
def run(label,factor):
 skin=Swan(factor)
 if label=='check':return
 H.prepare=lambda name,duration=None:(skin,skin.meta)
 sub=int(np.ceil(21.4*factor))
 H.run('high',dx=skin.inc,sub=sub,it=30,npc=4,omega=1.84,alpha=.985,vmax=13.25,save=True,dest=label)
if __name__=='__main__':run(sys.argv[1],float(sys.argv[2]))
