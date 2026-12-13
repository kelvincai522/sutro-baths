"""Armour both original seawalls and restore the foot of the rock overhangs.

Centre and datum are shared by the survey and the surf pass. Place stones
from the largest pieces down. Fit a tilted ellipsoid to each scan, keep a
small overlap below the surface and fill the remaining spaces with scree.
"""
from headland import *
from dataclasses import dataclass
from collections import defaultdict,Counter
from scipy.spatial import cKDTree
import json
P=M/'scans'
library=json.loads((M/'library.json').read_text())
stones=[k for k in library if library[k]['stone']]
shrubs=[k for k in library if library[k]['plant']]
coast=np.load(M/'coast.npz')
ground=coast['height']
smooth=nd.gaussian_filter(ground,1.4)
rng=np.random.default_rng(1829304)
def cx(pts):
 x,y=pts[:,:2].T
 q=np.clip((-x-6.55)/57.77,0.,1.)
 return y+22.31-.47*q-2.66*q*q
def top(p):
 return query(p[:,:2],ground)
def normals(p,step=.391):
 coords=p[:,:2]
 dx=query(coords-[step,0],smooth)-query(coords+[step,0],smooth)
 dy=query(coords-[0,step],smooth)-query(coords+[0,step],smooth)
 return norm(np.column_stack((dx,dy,np.full(len(dx),2*step))))
def aim(normal,spin):
 z=normal
 x=norm(np.cross(np.broadcast_to([0.,1.,0.],z.shape),z))
 y=norm(np.cross(z,x))
 w=spin[:,None];co=np.cos(w);si=np.sin(w)
 return np.stack((x*co+y*si,y*co-x*si,z),axis=2)
class Sequence:
 def __init__(self):self.names=[];self.spots=[];self.angles=[];self.scales=[];self.count=Counter()
 def append(self,name,xyz,rot,scale,level):
  if len(xyz)==0:return
  lod=library[name]['levels'][level]
  self.names.extend([lod[0]]*len(xyz))
  self.spots.append(xyz)
  euler=Rotation.from_matrix(rot).as_euler('xyz')
  self.angles.append(euler)
  self.scales.append(scale)
  self.count[lod[0]]+=len(xyz)
 def finish(self,label):
  names=sorted(set(self.names));lookup={k:i for i,k in enumerate(names)}
  pick=np.fromiter((lookup[i] for i in self.names),dtype=np.int32,count=len(self.names))
  pos=np.vstack(self.spots).astype('f')
  sca=np.vstack(self.scales).astype('f')
  ang=np.vstack(self.angles).astype('f')
  assert np.all(np.isfinite(pos)) and np.all(np.isfinite(ang)) and np.all(sca>0.)
  out=P/(label+'.npz')
  np.savez(out,names=np.array(names),index=pick,v=pos,scale=sca,r=ang)
  print(label,'total',len(pos),'objects',len(names),'bounds',pos.min(0).round(1),pos.max(0).round(1),flush=True)
def sloping(p,d):
 n=normals(p)
 # The longer dimension tends to settle along a contour, but rocks tipped at
 # impact and dislodged by surf turn out of the resting plane.
 spin=rng.uniform(-np.pi,np.pi,len(n))
 tilts=(rng.normal(size=(len(n),3))*[.405,.429,.048]).clip(-1.18,1.18)
 mask=rng.random(len(n))<.13
 tilts[mask,1]+=rng.choice([-1.,1.],mask.sum())*np.pi*.5
 return n,aim(n,spin)@Rotation.from_rotvec(tilts).as_matrix()
def scatter(seq,xy,r,classes):
 # Distinct crevices. Keep a fixed template for the scale tensor, so the
 # rough faces of a rotated slab replace the smooth terrain at the same site.
 surface=top(xy)
 p=np.column_stack((xy,surface))
 n,rot=sloping(p,r)
 k=rng.integers(0,len(stones),len(r))
 change=rng.random(len(k))<.118
 k[change]=rng.choice([1,2,3,4],change.sum())
 k[(k==0)&(r<.712)]=4
 for i,name in enumerate(stones):
  select=k==i
  span=np.array(library[name]['span'])
  z=span/np.max(span)
  size=2*r[select,None]*rng.uniform([.871,.839,.96],[1.296,1.248,1.37],(select.sum(),3))
  size*=np.minimum(1.,np.power(z,.64)*[1.189,1.21,1.148])
  # Project the measured outer envelope along the local ground normal
  # to decide how far each mass should stand proud.
  a=rot[select];b=n[select]
  raised=np.linalg.norm(np.einsum('nji,nj->ni',a,b)*size*.5,axis=1)
  amount=rng.uniform(-.191,.494,len(b))
  amount+=.124*(classes[select]==1)
  pos=p[select]+b*(raised*amount)[:,None]
  widths=r[select]
  camera=np.array([-50.,-39.,12.])
  dist=np.linalg.norm(pos-camera,axis=1)
  importance=2.*widths*2453./dist
  for j,(lo,hi) in enumerate(((104.,np.inf),(29.,104.),(-1.,29.))):
   here=(importance>=lo)&(importance<hi)
   if i==0 and not here.any():continue
   seq.append(name,pos[here],a[here],size[here]/span,j)
def candidates():
 # First the two old breakwaters. The grade at the foot of the western
 # seawall is mostly below water. The beginning of the jetty is buried
 # beneath the original rubble of the former aquarium.
 ext=((-64.6,-9.1,-33.9,-8.7,1),(-26.3,-7.0,-31.,92.4,2),
      (-89.2,-56.9,-41.,7.2,3),(-27.1,-11.,-50.,-28.,4),
      (-71.,-19.,84.,130.,5),(-117.,-28.,124.,221.,6))
 def pick(block):
  x0,x1,y0,y1,z=block
  N=int((29.2 if z<4 else 10.3)*(x1-x0)*(y1-y0))
  xy=rng.uniform([x0,y0],[x1,y1],(N,2))
  x,y=xy.T
  depth=top(xy)
  if z==1:
   gap=np.abs(cx(xy))
   # Leave an irregular trace of the central walk to Flag Rock.
   keep=(gap>1.019+.23*np.sin(.77*x))&(gap<7.45+.42*np.cos(.28*x))&(x<-13.17)
  if z==2:
   keep=(x<-9.81)&(x>-17.38-.78*np.sin(1.22*y)-rng.exponential(1.08,N))
  if z==3:
   keep=(depth<3.26)&(np.abs(cx(xy))>3.44)&(x<-61.)
  if z==4:
   keep=(depth>2.56)&(depth<7.61)&(y>-41.)
  if z==5 or z==6:
   keep=(depth<4.68)&(depth>.12)&(normals(xy)[:,2]>.414)&(rng.random(N)<.501)
  keep&=(depth>-.37)
  keep&=~((x>-11.16)&(y>61.)&(y<83.))
  return np.column_stack((xy[keep],depth[keep],np.full(keep.sum(),z)))
 return np.vstack([pick(t) for t in ext])
def settle():
 from numba import njit
 @njit(cache=True)
 def pack(p,r,sprinkled):
  count=len(r)
  done=np.zeros(count,np.bool_)
  side=2.3
  nx,ny=85,138
  tags=np.full(nx*ny,-1,np.int64)
  last=np.full(count,-1,np.int64)
  for k in range(count):
   x,y,z=p[k,0],p[k,1],p[k,2]
   col=int((x+124.)/side);row=int((y+64.)/side)
   pos=row*nx+col
   ok=True
   for yy in range(row-1,row+2):
    for xx in range(col-1,col+2):
     j=tags[yy*nx+xx]
     while j>=0:
      rr=(r[k]+r[j])*(.751+.142*sprinkled[k])
      if (x-p[j,0])**2+(y-p[j,1])**2+(z-p[j,2])**2<rr*rr:
       ok=False
       break
      j=last[j]
     if not ok:break
    if not ok:break
   if ok:
    done[k]=True
    last[k]=tags[pos]
    tags[pos]=k
  return done
 v=candidates();codes=v[:,3]
 scale=np.clip(np.exp(rng.normal(-1.576,.693,len(v))),.068,1.223)
 # Only a fraction of the largest stones should precede the local bed.
 u=rng.uniform(size=len(v))
 wide=(codes>2)
 scale*=np.where(wide,1.32,1.)
 scale=np.minimum(scale,1.322)
 guide=np.log(scale)+rng.normal(0.,1.14,len(v))+.26*wide
 order=np.argsort(-guide)
 v=v[order];scale=scale[order]
 mask=pack(v,scale,u)
 picked=v[mask]
 r=scale[mask]
 print('Settled',len(r),'of',len(v),'diameters',np.percentile(2.*r,[3,36,50,70,90,99]).round(3),'areas',Counter(picked[:,3]),flush=True)
 np.savez(M/'riprap.npz',p=picked,r=r)
 seq=Sequence()
 scatter(seq,picked[:,:2],r,picked[:,3])
 seq.finish('revetment')
def shelves():
 seq=Sequence()
 strata=[
 # Lean the foot of each scan into the original surface.
 ('coast_land_rocks_03_0',-49.5,-23.56,3.235,.221,-.165,-.427,1.253,1.19,1.169),
 ('coast_land_rocks_02_0',-59.92,-23.81,3.325,.479,.123,1.441,1.28,1.07,1.44),
 ('coast_land_rocks_03_0',-39.49,-24.26,3.16,.363,-.043,3.37,.94,.915,1.21),
 ('coast_land_rocks_02_0',-31.64,-24.392,3.133,.28,.022,-1.28,1.485,1.098,1.29),
 ('coast_land_rocks_03_0',-22.76,-24.511,3.08,.417,.062,-.239,1.26,1.17,1.039),
 ('coast_land_rocks_03_0',-80.17,-30.44,1.318,.09,.561,1.38,1.63,1.664,1.46),
 ('coast_land_rocks_02_0',-76.44,-35.89,1.365,.125,-.13,1.221,1.93,1.83,2.34),
 ('coast_land_rocks_02_0',-51.13,98.01,1.45,.237,.281,-1.099,2.182,1.66,2.13),
 ('coast_land_rocks_03_0',-52.81,114.132,1.688,.038,.091,-1.089,2.673,2.996,1.287)]
 for name,x,y,z,a,b,c,xs,ys,zs in strata:
  seq.append(name,np.array([[x,y,z]]),Rotation.from_euler('xyz',[[a,b,c]]).as_matrix(),np.array([[xs,ys,zs]]),0 if y<85 else 1)
 seq.finish('shoulders')
if __name__=='__main__':
 settle();shelves()
