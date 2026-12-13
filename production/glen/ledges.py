"""Domain and actual visible surfaces of the upper Point Lobos escarpment."""
from pathlib import Path
import sys,numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path.cwd()/'riprap'))
from rocks import camera,a as lenses
from survey import draw
d=Path('glen')
class Field:
 def __init__(self,name,key,offset):
  self.name=name
  self.offset=offset
  self.lib=dict(np.load(d/(key+'.npz')))
  file=dict(np.load(d/(name+'.npz')))
  self.p=file['p'].astype(float);self.s=file['s'].astype(float);self.t=file['t'].astype(float);self.i=file['i']
  self.rotation=R.from_euler('xyz',self.t).as_matrix()
  self.rc=np.stack([np.abs(self.lib['v'+str(j)]).max(0) for j in range(self.i.max()+1)])
  self.span=np.linalg.norm(self.rc[self.i]*self.s,axis=1)
 def pts(self,j):
  return (self.lib['v'+str(self.i[j])]*self.s[j])@self.rotation[j].T+self.p[j]
 def faces(self,j):
  return self.lib['q'+str(self.i[j])]
 def candidates(self):
  x,y,z=self.p.T;h=self.span
  return np.flatnonzero((x+h>-72)&(x-h<46)&(y+h>80.)&(y-h<166.)&(z+h>5.42))
 def expose(self,f,depth,idx,ratio=1):
  v=self.candidates();xy=camera(self.p[v],f)
  for j,coord in zip(v,xy):
   x,y,z=coord
   rim=self.span[j]*3000./max(z-self.span[j],.1)
   if z<3 or x+rim<0 or x-rim>2800 or y+rim<250 or y-rim>1440 or rim<4.:continue
   mesh=camera(self.pts(j),f);mesh[:,:2]/=ratio;draw(mesh,self.faces(j),j+self.offset,depth,idx)
 def save(self,dst):
  np.savez(dst,p=self.p.astype('f'),s=self.s.astype('f'),t=self.t.astype('f'),i=self.i)
def extent(x):
 return np.round(np.array([x.min(0),x.max(0)]),2)
def unit(x):
 return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-15)
elevation=dict(np.load(d/'elevation.npz'))
X=elevation['x'].astype('d')
Q=elevation['q']
L=elevation['attr'].astype('d')
def make_normals(x,q):
 a,b,c=x[q].transpose(1,0,2)
 face=np.cross(b-a,c-a)
 n=np.stack([np.bincount(q.ravel(),weights=np.repeat(k,3),minlength=len(x)) for k in face.T],axis=1)
 return unit(n)
bank=Field('Fractures','laid',10000)
stones=Field('Scree','worn',20000)
chips=Field('Southward spur','recessed',30000)
fields=[bank,stones,chips]
def render(f,ratio=1,x=X,q=Q):
 dep=np.ones((1540//ratio,2900//ratio))*1e5
 idx=np.ones_like(dep,dtype='i')*-1
 a=camera(x,f);a[:,:2]/=ratio
 draw(a,q,3500,dep,idx)
 for o in fields:o.expose(f,dep,idx,ratio)
 return idx,dep
if __name__=='__main__':
 for s in fields:
  a=s.candidates();print(s.name,len(a),extent(s.p[a]),np.quantile(s.span[a],[0,.33,.67,.92,.99,1]).round(2),flush=True)
 for f in (279,259,194,121):
  idx,dep=render(f)
  np.savez(d/('seen'+str(f)+'.npz'),idx=idx,dep=dep.astype('f'))
  tags,cts=np.unique(idx,return_counts=True)
  print(f,'Significant',[(s.name,int(np.sum((tags>=s.offset)&(tags<s.offset+10000)&(cts>70)))) for s in fields],flush=True)
