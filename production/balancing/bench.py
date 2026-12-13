from pathlib import Path
from functools import lru_cache
from types import SimpleNamespace as NS
from collections import Counter,defaultdict
from time import monotonic
from itertools import product
import ctypes as ct,sys,numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
import perch as P,footboard as B,npbody as nb,preview as pv
from perch import (_norm as length,_unit as unit,_mv as move,_dot as dot,_transpose as T,_x as X,_y as Y,_z as Z,_rotation as matrix,_xyz as xyz,_basis as basis,_q as quaternion,_ramp as ramp,_path as path,_arc as arc)
from preview import near,count
here=Path.cwd();sw=here/'balancing'
import os
prefix='W' if os.environ.get('WALK')=='1' else ''
with np.load(sw/(prefix+'camera.npz')) as z:scene=NS(**dict(z))
time=scene.f;proj=scene.proj
def I(f):
 return np.rint((np.asarray(f)-1000.)*4).astype(int)
def project(v,f):
 c=proj[I(f)]
 p=v@c[:,:3].T+c[:,3]
 return np.concatenate([p[...,:2]/p[...,3:]*np.array([1920.,-1080.])+[1920.,1080.],p[...,3:]],-1)
def eye(f):
 return scene.camera[I(f),:3,3]
@lru_cache(None)
def mesh(k=626,detail=False):
 key=prefix+str(k)+('D' if detail else 'B')
 with np.load(sw/(key+'.npz')) as z:m=NS(**dict(z))
 if detail:m.sk=mesh(k).sk;m.f=time
 m.k=k;m.detail=detail;m.key=key
 m.world=np.memmap(sw/(key+'World.bin'),mode='r',dtype='f',shape=(len(time),len(m.sub),3))
 m.bind=np.memmap(sw/(key+'Bind.bin'),mode='r',dtype='f',shape=(len(time),len(m.sub),3))
 m.dj=m.w.argmax(1);m.lb=m.w[m.tri].sum(1).argmax(1)
 m.weights=csr_matrix(m.w.astype(float)/np.maximum(m.w.sum(1,keepdims=True),1.e-8))
 return m
@lru_cache(None)
def prop(tag):
 with np.load(sw/(tag+'.npz')) as z:p=NS(**dict(z))
 p.mesh=p.v[p.tri];p.key=tag
 return p
def topology(m,ids):
 inv=np.full(len(m.base),-1,'i');inv[ids]=np.arange(len(ids))
 tri=inv[m.tri];tri=tri[(tri>=0).all(1)]
 e=np.unique(np.sort(np.vstack((tri[:,0:2],tri[:,1:],tri[:,[2,0]])),1),axis=0)
 G=csr_matrix((np.ones(len(e)),e.T),shape=(len(ids),len(ids)))
 return tri,e,G+G.T
def components(h,mask):
 ids=np.flatnonzero(mask);sub=h.G[ids][:,ids]
 n,lab=connected_components(sub)
 return [ids[lab==j] for j in range(n)]
def part(m,j):
 ids=np.flatnonzero(m.w[:,j]>.001)
 ix=np.searchsorted(m.sub,ids);assert np.array_equal(m.sub[ix],ids)
 s=1 if j<13 else -1
 root=m.sk[j,0]
 if j in (9,16):
  axes=B._palm_axes(m.k,s)@np.diag([1.,-s,1.])
 else:
  axes=np.array([[0.,s,0.],[-1.,0.,0.],[0.,0.,1.]])
 tri,edges,G=topology(m,ids)
 b=(m.base[ids]-root)@axes*1000.
 bind=(m.bind[:,ix].astype(float)-root)@axes*1000.
 return NS(j=j,s=s,m=m,ids=ids,ix=ix,tri=tri,edges=edges,G=G,axis=axes,
           root=root,q=b,local=bind,world=m.world[:,ix].astype(float),
           weight=m.w[ids,j],key=m.key+' '+P.BONES[j])
def player(k):
 m=mesh(k)
 p=P._Player(m.f,m.sk,m.loc,quaternion(m.root),m.q,m.scale)
 p.k=k;p.raw=m.raw;p.rest=m.rest;p.orig=m.q;p._loc=m.loc.copy();p._scale=m.scale.copy()
 p.audit={}
 return p
class Actor(nb.Actor):
 def __init__(self,k=626,detail=False,p=None):
  self.k=k;self.m=mesh(k,detail);self.detail=detail;self.scale=mesh(k).scale
  self.f=time;self.extra=None;self.pose(player(k) if p is None else p);self.displacements=[]
 def pose(self,p):
  self.p=p;self.q=p.q;self.loc=p.loc;self.R=p.root;self.scale=p.scale;self.sk=p.sk;self.P,self.A=p.pose()
  self.W=self.R*self.scale[:,None,:];self.pos=self.world(self.P)
  self.ends=self.world(nb.heads(self.sk,self.P,self.A))
 def impl(self,f):
  i=self.index(f);m=self.m
  if self.detail:
   v=m.base.astype(float);v[m.sub]=m.bind[i]
  else:v=m.bind[i].astype(float)
  for ids,delta in self.displacements:v[ids]+=delta[i]
  return v
 def attach(self,ids,delta):self.displacements.append((ids,delta))
 def positions(self,f,ids=None):return self.skin(f,ids,True)
 def sequence(self,h):return np.stack([self.positions(f,h.ids) for f in self.f])
if __name__=='__main__':
 for k in (626,627):
  m=mesh(k);a=Actor(k)
  print(k,'loc',m.loc[0],'scale',m.scale[0],'sk',m.sk.shape,'world',m.world.shape)
  for j in (9,12,16,19):
   h=part(m,j)
   err=length(a.positions(1035.,h.ids)-h.world[I(1035.)]).max()
   print(P.BONES[j],len(h.ids),np.rint(h.q.min(0)).astype(int),np.rint(h.q.max(0)).astype(int),'bind shift max mm',round(float(length(h.local-h.q).max()),4),'skin err mm',round(float(err*1.e3),4))
