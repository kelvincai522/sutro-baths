"""Place scanned whole cobbles against both the ground and earlier scans."""
from pathlib import Path
import sys,bpy,numpy as np
from math import sqrt,pi,cos,sin
from mathutils.bvhtree import BVHTree
from random import Random
D=Path(__file__).resolve().parent
W=D.parent
sys.path.insert(0,str(W))
from breccia import _body,_Packing,_specimens,_radius,_angles
def bed():
 xyz=[];faces=[];offset=0
 for n in ('point_lobos','flag_rock'):
  d=np.load(W/'ground'/'model'/(n+'.npz'))
  v=d['v'];x,y,z=v.T
  ok=(x>-70)&(x<-30)&(y>-42)&(y<-20)
  tri=d['f']
  sub=tri[ok[tri].all(1)]
  rank=np.cumsum(ok,dtype=np.int32)-1
  xyz.append(v[ok]);faces.append(offset+rank[sub]);offset+=ok.sum()
 b=BVHTree.FromPolygons(np.concatenate(xyz).tolist(),np.concatenate(faces).tolist(),all_triangles=True)
 def height(x,y):
  p=b.ray_cast((x,y,15.),(0.,0.,-1.),30.)[0]
  if p is None:return -8.
  return p.z
 return height
def occupied():
 old=np.load(D/'full.npz')
 v=old['v'];counts=old['n']
 off=0
 for p,size in zip(old['pos'],counts):
  a=v[off:off+size];off+=size
  d=a-p
  if a[:,2].min()>3.47 or a[:,1].max()<-34. or a[:,1].min()>-24. or a[:,0].min()>-32.: continue
  yield p,_radius(d),d
def make():
 z=bed()
 rng=Random(893567)
 b=bpy
 b.ops.wm.read_factory_settings(use_empty=True)
 with b.data.libraries.load(str(W.parent/'scene'/'GALE.blend'),link=False) as (a,q):
  q.objects=['Footings and breakwaters • blocks']
 objs=sorted(b.data.collections['Specimens • set_rocks'].objects,key=lambda t:t.name)
 rocks,small=_specimens('set_rocks')
 packing=_Packing(list(occupied()))
 fields=[]
 # Groups around actual protrusions. Change cluster length and screen
 # the deposition against existing buttresses and the protruding spur.
 clusters=[(-60.46,-27.43,1.49),(-59.77,-28.10,1.074),(-58.66,-27.14,.903),(-56.31,-27.78,1.29),
           (-55.39,-27.42,1.93),(-53.018,-27.78,.827),(-52.26,-28.19,1.2),(-50.29,-28.42,1.29),
           (-48.58,-28.51,.92),(-47.83,-29.184,.845),(-46.37,-28.39,.81),(-44.17,-28.29,.56),
           (-42.741,-28.971,.581),(-39.821,-28.864,.413),(-36.71,-28.85,.365)]
 candidates=[]
 for j,(x0,y0,s) in enumerate(clusters):
  for i in range(69):
   k=0 if i==0 else (1 if i<6 else (2 if i<17 else 3))
   size=([rng.uniform(.728,1.19),rng.uniform(.458,.826),rng.uniform(.22,.531),rng.uniform(.041,.253)][k])*s
   u=rng.gauss(0.,.592 if k else .056)
   v=rng.gauss(0.,.381 if k else .039)
   candidates.append((size,x0+u,y0+v))
 for i in range(865):
  x=rng.uniform(-61.55,-36.);y=-27.5-.058*(x+58.)+rng.gauss(-.073,.775)
  candidates.append((.048+rng.random()**1.82*(.29 if x>-46 else .452),x,y))
 landed=[]
 rng2=Random(1312)
 more=[]
 for _ in range(2770):
  x=rng2.uniform(-60.95,-37.81)
  y=-27.65-.06*(x+58.)+rng2.gauss(.012,.768)
  more.append((.042+rng2.random()**1.515*.114,x,y))
 for size,x,y in sorted(candidates,reverse=True)+sorted(more,reverse=True):
  floor=z(x,y)
  if floor>1.962 or floor<-.83 or (floor<.147 and size<.453):continue
  # Reserve angular pieces for the largest visible silhouettes.
  k=rng.choice(small)
  if size>.79:k=rng.choice([16,28,31,34,40,43,46,52,55,7])-2
  elif size>.248:k-=1
  orig=rocks[k]
  scale=size/np.ptp(orig,axis=0).max()*np.array([rng.uniform(.791,1.174),rng.uniform(.829,1.181),rng.uniform(.796,1.31)],'f')
  turn=_angles(x,y,size,z,rng,False)
  cloud=orig*scale
  _,r,delta=_body((x,y,0.),cloud,turn)
  shift=rng.uniform(.127,.373)*min(np.ptp(delta[:,2]),size)
  sample=delta[::max(1,len(delta)//282)]
  gaps=np.array([z(x+a,y+b)-c for a,b,c in sample])
  center=min(np.quantile(gaps,.968)-.042*size,gaps.max()-shift)
  if center+delta[:,2].max()<floor+.168*size:continue
  if abs(floor-center)>size*.675:continue
  p=np.array([x,y,center],'f')
  if not packing.reserve((p,r,delta)):continue
  fields.append((p,k,scale,turn));landed.append([size,x,y,center+delta[:,2].max(),center-gaps.max()])
 values=list(zip(*fields))
 p,k,scale,turn=[np.array(a,dtype) for a,dtype in zip(values,('f','i','f','f'))]
 np.savez(D/'placement.npz',xyz=p,index=k,scale=scale,angles=turn)
 clouds=[];tri=[];offset=0
 for q,j,a,turn in fields:
  v=_body(q,rocks[j]*a,turn)[2]+q
  me=objs[j].data;me.calc_loop_triangles()
  f=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',f.ravel())
  clouds.append(v);tri.append(f+offset);offset+=len(v)
 np.savez(D/'fresh.npz',v=np.concatenate(clouds),f=np.concatenate(tri))
 print('Added',len(p),'pieces of riprap. Embedded distance from',np.array(landed)[:,4].max().round(4),'m.')
 print('XYZ heights and size',np.round(np.array(landed)[:17],3))
 print('Break surface',np.sum(np.array(landed)[:,3]>1.32),'top at',np.array(landed)[:,3].max(),flush=True)
if __name__=='__main__':make()
