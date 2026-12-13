"""Project the actual scan triangles to find identifiable repetitions near the rail."""
from rocks import *
from numba import njit
import sys
@njit(cache=True)
def draw(xyz,triangles,tag,depth,index):
 width=depth.shape[1];height=depth.shape[0]
 for i in range(len(triangles)):
  a,b,c=triangles[i]
  x0,y0,z0=xyz[a]
  x1,y1,z1=xyz[b]
  x2,y2,z2=xyz[c]
  if min(z0,z1,z2)<2.:continue
  left=max(0,int(np.ceil(min(x0,x1,x2))))
  right=min(width-1,int(np.floor(max(x0,x1,x2))))
  if left>right:continue
  bottom=max(0,int(np.ceil(min(y0,y1,y2))))
  top=min(height-1,int(np.floor(max(y0,y1,y2))))
  if bottom>top:continue
  det=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
  if abs(det)<1.e-15:continue
  for y in range(bottom,top+1):
   for x in range(left,right+1):
    u=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/det
    v=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/det
    if min(u,v,1-u-v)<0.:continue
    z=z0+u*(z1-z0)+v*(z2-z0)
    if z<depth[y,x]:
     depth[y,x]=z;index[y,x]=tag
def silhouette(f,scale=2):
 view=camera(P,f)
 x,y,z=view.T
 scope=(P[:,1]<-15)&(P[:,0]<-21)&(P[:,0]>-60)&(P[:,1]>-39)
 cloud=np.array([np.max(np.linalg.norm(V[i],axis=1)) for i in range(len(V))])[I]*np.max(S,axis=-1)
 rim=cloud*3000./np.maximum(z-cloud,.1)
 valid=scope&(z>1.)&(x+rim>0)&(x-rim<3840)&(y+rim>910)&(y-rim<2160)&(rim>25.)
 n=np.zeros((2160//scale,3840//scale),np.int32)-1
 d=np.ones(n.shape,'d')*1e6
 for j in np.flatnonzero(valid):
  xy=camera(shape(j),f);xy[:,:2]/=scale
  draw(xy,a['f'+str(I[j])],j,d,n)
 good=n>=0
 counts=np.bincount(n[good],minlength=len(P))*scale**2
 print('F',f,'candidates',valid.sum(),'visible',len(counts[counts>2200]),'target',counts[9681],counts[9684],flush=True)
 return counts
if __name__=='__main__':
 frames=(29,72,121,159,174,194)
 counts=np.stack([silhouette(t) for t in frames])
 largest=np.max(counts,axis=0);np.save('riprap/visible.npy',counts)
 shown=np.argsort(-largest)
 shown=shown[largest[shown]>1480]
 basis=R.transpose(0,2,1)
 for j in shown:
  for k in shown:
   if j<=k or family(j)!=family(k):continue
   for t,u in enumerate(frames):
    if min(counts[t,j],counts[t,k])<1650:continue
    locs=camera(P[[j,k]],u)[:,:2]
    d=np.linalg.norm(locs[0]-locs[1])
    c=a['C'+str(u)]
    w=basis[j]@(c-P[j]);v=basis[k]@(c-P[k])
    diff=np.arccos(np.clip(w@v/np.linalg.norm(w)/np.linalg.norm(v),-1.,1.))*180./np.pi
    if d<1425 and diff<41.:
     print('Pair',j,int(I[j]),k,int(I[k]),'F',u,'angle',round(diff,1),'px',round(d),'area',counts[t,j],counts[t,k],flush=True)
     break
