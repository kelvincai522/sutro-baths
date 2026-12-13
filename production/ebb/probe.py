from pathlib import Path
import os,sys
import numpy as np
from scipy.spatial.transform import Rotation
from slowpull import PARENTS,X,Y,Z,basis,inverse,move,matrix,quaternion,unit,xyz
if os.getenv("EBB_DRAFT","0")=="1":
 import ebb_dev as draft
 sys.modules["ebb"]=draft
from toboggan import _BONES,_ease,_through
from swanfall import pose,skin_transforms
TMP=Path(__file__).resolve().parent
IDS=(288,293,294)
class Data(dict):
 def __init__(self,n):
  super().__init__()
  self.n=n
  self.handle=np.load(TMP/f'{n}.npz')
  self.sk=self['sk'].astype('d')
  self.rest=self['rest'].astype('d')
  self.v=self['V'].astype('d')
  self.w=self['W'].astype('d')
  self.tri=self['T']
  self.mat=self['M']
  self.bone=self.sk[:,1]-self.sk[:,0]
  self.lenb=np.linalg.norm(self.bone,axis=1)
  self.size=self.sk[5,0,2]/.632
 def __missing__(self,k):
  val=self.handle[k];self[k]=val;return val
 def action(self,f,new=False,info=False):
  def read(j,d=4):
   return np.stack([np.interp(f,*self[f'curve_{j}_{k}'].T) for k in range(d)],axis=-1)
  p,r=read(25,3),read(26)
  q=np.stack([read(j) for j in range(25)],axis=1)
  q[...,1:]=np.einsum('fji,jki->fjk',q[...,1:],self.rest)
  if new:
   from ebb import swim
   self.notes={} if info else None
   p,r,q=swim(self.n,f,self.sk,p,r,q,self.notes)
  return p,r,q
 def frames(self,f,new=False,info=False):
  p,r,q=self.action(f,new,info)
  a,b=pose(self.sk,q)
  mat=matrix(r)
  points=p[:,None]+move(mat[:,None],a)
  frames=mat[:,None]@b
  return points,frames
 def skin(self,p,r,idx=slice(None),dv=0.):
  d,s=skin_transforms(self.sk,p,r,self.w[idx])
  return move(d,self.v[idx]+dv)+s
 def projected(self,p,f,refract=False):
  def read(k):
   return self[k][np.rint((f-.5)*4.).astype(int)]
  shp=(-1,)+(1,)*(p.ndim-2)
  a=read('camera')
  c=a[:,:3,3].reshape(shp+(3,))
  d=p-c
  if refract:
   z=np.minimum(0.,p[...,2])
   h=np.linalg.norm(d[...,:2],axis=-1)
   m=1.333**2
   dz=c[...,2]-z/1.333
   for j in range(5): dz=c[...,2]-z/np.sqrt(m+(m-1.)*(h/dz)**2)
   d[...,2]=np.where(z<0,-dz,d[...,2])
  d=np.einsum('f...i,fij->f...j',d,a[:,:3,:3])
  r=read('lens').reshape(shp)*(3840./36.)
  return np.stack([1920.-r*d[...,0]/d[...,2],1080.+r*d[...,1]/d[...,2],-d[...,2]],axis=-1)
 def verify(self):
  f=np.array([1.,34.,47.,61.,105.])
  p,r=self.frames(f)
  print(self.n,'scale',round(self.size,4),'bone lengths',self.lenb[:13].round(4))
  print('rest',self.sk[:13,0].round(4))
  for t,pt,mt in zip(f,p,r):
   posed=self.skin(pt,mt)
   delta=np.linalg.norm(posed-self['pre'+str(t)],axis=1)
   print('F',t,'max joint err',np.abs(pt-self['prej'+str(t)]).max().round(7),'mesh err',np.quantile(delta,[.5,.95,1.]).round(7),'z',np.min(posed[:,2]).round(3),np.max(posed[:,2]).round(3))
def euler(q):
 return Rotation.from_matrix(q).as_euler('ZXY',degrees=True)
def original():
 for n in IDS:
  a=Data(n)
  a.verify()
  f=np.arange(1,113,8.)
  p,r=a.frames(f)
  v=np.stack([p[:,j]+move(r[:,j],.9*a.bone[j]) for j in (9,16)],axis=1)
  m=p[:,5]+move(r[:,5],a.size*np.array([0.,-.124,.013]))
  S=p[:,[7,14]]
  q=a.projected(m,f)
  print('frame pelvis-ZXY chest-ZXY head-ZXY mouthZ shouldersZ elbowsZ wristsZ tipsZ u,v')
  b=np.c_[f,euler(r[:,0]),euler(r[:,3]),euler(r[:,5]),m[:,2]*100,p[:,[7,14,8,15,9,16],2]*100,v[:,:,2]*100,q[:,:2]]
  print(b.round().astype(int))
if __name__=='__main__':original()
