"""Long plunge. Resolve a high elbow recovery, entry and kick in a moving solid FLIP tank."""
from pathlib import Path
import sys,json,math,time,os
import numpy as np
from scipy.interpolate import CubicSpline
D=Path(__file__).resolve().parent
root=D.parent
sys.path.insert(0,str(root))
import hydro as H
from impact.surface import balanced as B
from slowpull import Z
from hydro import ensure
G=B.G
class Body:
 def __init__(self,d):
  # The capture is already world space, including animated shoulder and hand poses.
  self.p=d['arm'][...,-1];self.Q=d['arm'][...,:3]
  self.B=d['sk'][:,1]-d['sk'][:,0]
  self.s=d['sk'][5,0,2]/.632
 def point(self,k,ofs=(0.,0.,0.)):return self.p[:,k]+self.Q[:,k]@np.asarray(ofs)
class Skin(B.Skin):
 def __init__(self,k,label,dx):
  d=np.load(D/f'measure{k}.npz')
  self.f=d['f'];self.n=len(self.f);self.k=k
  self.stride=self.f[1]-self.f[0]
  assert abs(self.stride-.25)<.001 or abs(self.stride-.5)<.001
  self.src=d
  p=d['p']
  body=Body(d)
  assert .815<body.s<1.201,(k,body.s)
  mn=p.min(axis=(0,1));mx=p.max(axis=(0,1))
  self.c=tuple(map(float,.5*(mn+mx)[:2]))
  self.az=math.pi/2 if k in (252,241) else -math.pi/2
  self.p=np.ascontiguousarray((p-np.float32([*self.c,0.]))@Z(np.rad2deg(self.az)),np.float32)
  self.u=np.ascontiguousarray(np.gradient(self.p,self.stride/24.,axis=0),'f')
  caps=H.body_proxy(body,self.c,self.az)
  caps[...,3]*=.881
  self.proxy=CubicSpline((self.f-1.)/24.,caps)
  self.first=True
  self.inc=dx
  self.lo=int(self.f[0]);self.hi=int(self.f[-1])
  a,b,c=np.max(abs(self.p),axis=(0,1))
  self.meta=dict(angle=self.az,origin=self.c,start=self.lo-1,end=self.hi-1,
        area=[float(-a-.429),float(a+.639),float(max(1.318,b+.611)),float(max(.81,-mn[2]+.113)),float(max(.527,mx[2]+.229))])
  print('Layout',k,self.meta,body.s,'dx',dx,'maximum speed',np.max(np.linalg.norm(self.u,axis=2)),flush=True)
 def topology(self):
  d=self.src
  tri=d['idx'];mat=d['mat']
  t=np.ascontiguousarray(tri[np.isin(mat,[0,5,6,7,8])],'i')
  n=self.p.shape[1]
  assert np.min(t)>=0 and np.max(t)<n
  ensure(G.faces(n,len(t),t.ctypes.data))
  self.first=False
 def mesh(self,t):
  z=(t*24.+1.-self.f[0])/self.stride
  i=min(self.n-2,max(0,int(z)))
  r=z-i;h=24./self.stride
  assert -.00001<=r<=1.00001
  p=self.p[i];q=self.p[i+1];a=self.u[i];b=self.u[i+1]
  off=q-p
  C=off*(3.*h)-2.*a-b;E=off*(-2.*h)+a+b
  u=a+r*(2.*C+3.*r*E)
  x=p+(r/h)*(a+r*(C+r*E))
  return np.float32(x),np.float32(u)
 def __call__(self,t,der=0):
  if not der:
   if self.first:self.topology()
   B.upload(*self.mesh(t))
  return self.proxy(t,der)
def run(k,label,mode='fine'):
 dx,sub,it,npc,omega,alpha={'regular':(.0134,22,24,5,1.841,.977), 'proof':(.022,13,17,4,1.811,.968),
                           'fine':(.0114,24,27,5,1.846,.978),
                           'mid':(.0168,18,23,4,1.828,.976),
                           'detail':(.00987,28,29,6,1.852,.981)}[mode]
 skin=Skin(k,label,dx)
 H.prepare=lambda name,duration=None:(skin,skin.meta)
 # End each step with a pressure projection. The trim at launch excludes
 # the volume of the submerged limbs before gravity and the stroke begin.
 H.run('stroke',dx=dx,sub=sub,it=it,npc=npc,omega=omega,alpha=alpha,vmax=8.68,save=True,dest=f'{label}{k}')
if __name__=='__main__':run(int(sys.argv[1]),*sys.argv[2:])
