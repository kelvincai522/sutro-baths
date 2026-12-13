"""Fine detailing for the closest moving subject. All additional meshes use the original skinning weights."""
from pathlib import Path
import numpy as np,math,json,itertools
from scipy.interpolate import griddata,RectBivariateSpline
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent/'geometry'
def arr(a):return np.array(a,dtype='f')
def unit(v):
 m=np.sqrt((v*v).sum(axis=-1,keepdims=True))
 return v/np.maximum(m,1e-10)
def directions(n):
 x=np.zeros_like(n)
 x[...,0]=1
 y=np.zeros_like(n);y[...,2]=1
 t=unit(np.cross(n,np.where(abs(n[...,0:1])>.86,y,x)))
 b=unit(np.cross(n,t))
 return t,b
def circular(n):
 a=np.arange(n)*np.pi*2./n
 return np.cos(a)[None,:,None],np.sin(a)[None,:,None]
def ramp(x,l,h):
 t=np.clip((x-l)/(h-l),0.,1.)
 return t*t*(3.-2.*t)
class Scalp:
 def __init__(self,o):
  self.src=o
  self.c=np.array([0.,-.046,.682])
  self.r=np.array([.076,.107,.106])
  v=o.v
  # Swept-back coordinates in the reference head frame.
  def params(t):
   q=(t-self.c)/self.r
   m=np.linalg.norm(q,axis=-1)
   return np.arcsin(q[:,0]/np.maximum(m,1.e-8)),np.arctan2(q[:,2],-q[:,1]),m
  self.params=params
  self.us=np.linspace(-1.23,1.23,310)
  self.ts=np.linspace(-.05,2.925,400)
  ux,ty=np.meshgrid(self.us,self.ts,indexing='ij')
  self.grid=ux,ty
  def sample_mat(key):
   a=v[np.unique(o.sub(key))]
   if key=='skin':a=a[a[:,2]>.641]
   u,t,mag=params(a)
   g=(abs(u)<1.55)&(t<3.137)&(t>-.233)
   a=a[g];mag=mag[g];u=u[g];t=t[g]
   arr=np.zeros_like(ux)
   # outer radius on each projected triangle.
   for tri in o.sub(key):
    b=v[tri]
    if np.any(b[:,2]<.637):continue
    u,d,m=params(b)
    if np.ptp(d)>.92 or np.ptp(u)>.8:continue
    x1,x2=np.searchsorted(self.us,[u.min(),u.max()]);y1,y2=np.searchsorted(self.ts,[d.min(),d.max()])
    if x1==x2 or y1==y2:continue
    slc=np.s_[x1:x2,y1:y2]
    xx=ux[slc]-u[0]; yy=ty[slc]-d[0]
    a1,b1=u[1]-u[0],d[1]-d[0];a2,b2=u[2]-u[0],d[2]-d[0]
    determinant=a1*b2-a2*b1
    if abs(determinant)<1e-10:continue
    t1=(xx*b2-yy*a2)/determinant;t2=(yy*a1-xx*b1)/determinant
    good=(t1>=-.005)&(t2>=-.005)&(t1+t2<=1.005)
    rad=m[0]+t1*(m[1]-m[0])+t2*(m[2]-m[0])
    arr[slc][good]=np.maximum(arr[slc][good],rad[good])
   return arr
  skin=sample_mat('skin');hair=sample_mat('hair')
  loc=distance_transform_edt(skin<=1e-5,return_indices=True,return_distances=False)
  skin=skin[tuple(loc)]
  def filt(q,sigma):return RectBivariateSpline(self.us,self.ts,gaussian_filter(q,sigma))
  self.skin=filt(skin,1.32)
  self.hair=filt(np.maximum(skin,hair),2.21)
  self.cover=hair>0.
  self.surface=np.maximum(skin,hair)
 def at(self,u,t,offset=0.,k=1):
  # mm offset is along the scaled scalp radius.
  a=self.skin.ev(u,t)
  if np.max(k)>0.:
   b=self.hair.ev(u,t)
   a+=k*(b-a)
  mag=a+np.asarray(offset)*.01
  du=np.sin(u);a=np.cos(u)
  return self.c+self.r*(mag[...,None]*np.stack([du,-a*np.cos(t),a*np.sin(t)],axis=-1))
 def info(self):
  for u in [0,.07,.14,.2,.31,.4,.5,.6,.7,.8,.9,1.,1.1,1.2]:
   i=np.searchsorted(self.us,u)
   q=np.nonzero(self.cover[i])[0];q=q[q>8]
   if not len(q):continue
   start,end=self.ts[q[0]],self.ts[q[-1]]
   print('u %.2f start %.3f (%.0f°) end %.3f, xyz '%(u,start,np.rad2deg(start),end),np.round(self.at(u,start)*1e3,2),'detail',np.round(100.*(self.hair.ev(u,[start,.8,1.1,1.4,1.7])-self.skin.ev(u,[start,.8,1.1,1.4,1.7])),2))
class Asset:
 def __init__(self,key='bm05',seed=830):
  d=np.load(P/'people'/(key+'.npz'))
  self.v=d['v'].astype('d');self.f=d['f'];self.mi=d['mi'];self.w=d['w'].astype('d')/255.
  self.mats=list(d['materials'])
  self.key=key;self.rng=np.random.default_rng(seed)
  self.verts=[];self.faces=[];self.ids=[];self.weights=[]
  self.tot=0;self.bones=list(d['bones']);self.bone=self.bones.index('Head')
 def sub(self,name):
  return self.f[self.mi==self.mats.index(name)]
if __name__=='__main__':
 o=Asset()
 s=Scalp(o)
 s.info()
