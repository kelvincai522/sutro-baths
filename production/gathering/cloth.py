from pathlib import Path
from functools import lru_cache
from types import SimpleNamespace as NS
from collections import Counter,defaultdict
from time import monotonic
import sys,ctypes as ct,numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from scipy.interpolate import CubicSpline
import perch as P
from perch import (_norm as length,_unit as unit,_mv as move,_dot as dot,_transpose as T,_x as X,_y as Y,_z as Z,_rotation as matrix,_xyz as xyz,_basis as basis,_q as quaternion,_ramp as ramp,_path as path,_arc as arc)
from movie import *
lib=ct.CDLL(str(sw/'check.so'))
ptr=ct.c_void_p;integer=ct.c_int
lib.crossings.argtypes=[integer,ptr,integer,ptr,ptr,integer,ptr]
lib.near.argtypes=[integer,ptr,integer,ptr,ptr,ptr];lib.near.restype=None
lib.draw.argtypes=[integer,ptr,ptr,integer,ptr,ptr,ptr,ptr,integer,integer,ptr];lib.draw.restype=None
def cast(x,kind='d'):return np.require(x,dtype=kind,requirements=['C','A'])
def addr(x):return x.ctypes.data
def near(points,tri):
 points=cast(points);tri=cast(tri);assert len(tri)
 q=np.empty_like(points);ix=np.empty(len(points),'i')
 lib.near(len(points),addr(points),len(tri),addr(tri),addr(q),addr(ix))
 return length(points-q),q,ix
def collision(a,b=None,tri=None,buf=16000):
 a=cast(a);b=a if b is None else cast(b)
 if tri is not None:tri=cast(tri,'i')
 out=np.empty((buf,2),'i')
 n=lib.crossings(len(a),addr(a),len(b),addr(b),addr(tri) if tri is not None else None,buf,addr(out))
 assert n<=buf,n
 return out[:n]
def selfhit(v,t):return collision(v[t],tri=t)
def edges(tri,count=False):
 return np.unique(np.sort(np.vstack((tri[:,:2],tri[:,1:],tri[:,[2,0]])),axis=1),axis=0,return_counts=count)
def graph(n,e):
 G=csr_matrix((np.ones(len(e)),e.T),shape=(n,n));return G+G.T
def components(n,e):
 G=graph(n,e)
 size,lab=connected_components(G)
 return [np.flatnonzero(lab==i) for i in range(size)],lab
def topology(m,ids):
 ix=np.full(len(m.base),-1,'i');ix[ids]=np.arange(len(ids))
 t=ix[m.tri];ok=(t>=0).all(1)
 return t[ok],np.flatnonzero(ok)
def cluster(items,dt=.25):
 res=[]
 for f,v in items:
  if not v:continue
  if res and f-res[-1][1]<=dt+.0001:res[-1][1]=float(f);res[-1][2]=max(int(v),res[-1][2])
  else:res.append([float(f),float(f),int(v)])
 return res
def load(name):
 with np.load(sw/(name+'.npz')) as z:return NS(**dict(z))
scene=load('camera')
time=scene.f
def I(f):return np.rint((np.asarray(f)-time[0])*4.).astype(int)
def project(v,f):
 c=scene.proj[I(f)]
 p=v@c[:,:3].T+c[:,3]
 return np.concatenate([p[...,:2]/p[...,3:]*np.array([1920.,-1080.])+[1920.,1080.],p[...,3:]],-1)
def world(m,v,f=None):
 M=m.matrix if f is None else m.matrix[I(f)]
 if M.ndim==2:return v@M[:3,:3].T+M[:3,3]
 if v.ndim==2:return move(M[:,:3,:3],v)+M[:,:3,3]
 return v@T(M[:,:3,:3])+M[:,None,:3,3]
def local(m,v,f=None):
 M=m.matrix if f is None else m.matrix[I(f)]
 if M.ndim==2:return (v-M[:3,3])@M[:3,:3]
 if v.ndim==2:return move(T(M[:,:3,:3]),v-M[:,:3,3])
 return (v-M[:,None,:3,3])@M[:,:3,:3]
@lru_cache(None)
def mesh(k,detail=False):
 key=str(k)+('D' if detail else 'B')
 m=load(key);m.k=k;m.detail=detail;m.key=key
 m.v=np.memmap(sw/(key+'posed.bin'),shape=(len(time),len(m.ids),3),dtype='f',mode='r')
 m.p=m.bind[2].astype(float);m.base=m.base.astype(float)
 m.dj=m.w.argmax(1);m.lb=m.w[m.tri].sum(1).argmax(1)
 m.edge=edges(m.tri);m.parts,m.group=components(len(m.base),m.edge);m.g=m.group[m.tri[:,0]]
 if detail:m.sk=mesh(k).sk
 return m
def facegeom(v,tri):
 a,b,c=np.moveaxis(v[tri],1,0);cross=np.cross(b-a,c-a)
 return length(cross)*.5,unit(cross)
def describe(m):
 print('actor',m.key,'components',len(m.parts),'matrix',np.round(m.matrix[I(172.)],3))
 print('master pose',np.round(length(m.p-m.base).max()*1000.,1),'dynamic bind',np.round(length(m.bind-m.p).max((1))*1000.,2))
 for ix,ids in enumerate(m.parts):
  if len(ids)<20:continue
  t=np.flatnonzero(m.g==ix)
  v=m.p[ids];lo=np.rint(v.min(0)*1000.).astype(int);hi=np.rint(v.max(0)*1000.).astype(int)
  if lo[2]>330:continue
  values=np.unique(m.mi[t]);bones=np.unique(m.dj[ids])
  print('%2d %5d %5d %5d'%(ix,len(ids),ids.min(),ids.max()),lo,hi,values.tolist(),bones.tolist())
if __name__=='__main__':
 for k in pair:describe(mesh(k))
