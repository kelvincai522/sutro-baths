"""Recess fragments into an outcrop or let them settle on low ledges, never projecting loose material from a sheer face."""
from bench import *
from trimesh.triangles import closest_point
def rest(label):
 patch=dict(np.load(d/('beds'+label+'.npz')))
 x=patch['p'].astype('d');q=patch['q']
 a,b,c=x[q].transpose(1,0,2);norm=unit(np.cross(b-a,c-a))
 tree=cKDTree((a+b+c)/3)
 normals=dict(np.load(d/'bench.npz'))['k'][q].mean(1)
 rng=np.random.default_rng(2227)
 records={}
 for group,s in enumerate((chips,stones)):
  u,v,w=s.p.T
  use=np.flatnonzero((u>=-27.)&(u<=34.1)&(v>=108.)&(v<=135.)&(w>=17.)&(w<29.))
  # Measure the nearest contact on the newly sculpted surface, not at a grid vertex.
  candidates=tree.query(s.p[use],k=80)[1].ravel()
  closest=closest_point(x[q[candidates]],np.repeat(s.p[use],80,axis=0)).reshape(-1,80,3)
  k=np.arange(len(use))
  pick=np.linalg.norm(closest-s.p[use,None],axis=-1).argmin(1)
  a0=closest[k,pick]
  f=candidates.reshape(-1,80)[k,pick]
  estimates=unit(norm[f]+normals[f]*2.0)
  changed=[];depth=[]
  for n,(idx,surf,basis) in enumerate(zip(use,a0,estimates)):
   if np.linalg.norm(surf-s.p[idx])>2.2:continue
   if area(surf[None,:])[0]<.025:continue
   if basis[2]>.86 and s.span[idx]<.45:continue
   gravity=np.clip(1.-basis[2]**2,0.,1.)
   fac=(1.-.52*gravity)*rng.uniform(.81,1.04)
   s.s[idx]*=fac
   vtx=s.pts(idx)-s.p[idx]
   points=vtx@basis
   # Azimuth and angular relief come from real scan fragments. Keep enough
   # of the block embedded for the bedding plane to support its centre.
   depth_ratio=.68+.205*gravity+.035*rng.random() if basis[2]<.8 else .46+.271*gravity+.07*rng.random()
   plane=np.quantile(points,depth_ratio)
   s.p[idx]=surf-basis*plane
   assert points.min()<plane<points.max()
   depth.append((np.mean(points<plane),np.max(points-plane),np.min(points-plane)))
   changed.append(idx)
  print(s.name,len(changed),np.round(np.quantile(depth,[.1,.5,.9],axis=0),2))
  j=np.array(changed)
  tag=str(group)
  records['j'+tag]=j
  records['p'+tag]=s.p[j].astype('f')
  records['s'+tag]=s.s[j].astype('f')
  records['i'+tag]=s.i[j]
 np.savez(d/('talus'+label+'.npz'),**records)
if __name__=='__main__':rest(sys.argv[1])
