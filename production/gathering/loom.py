from stitches import *
from scipy.ndimage import gaussian_filter1d,gaussian_filter
def retarget(src,tri,dst):
 # Barycentric coordinates on the actual closed garment strips.
 v=src[tri].copy();u=v[:,:,0];u[:]=u-np.rint(u-u[:,:1])
 center=v.mean(1)
 tree=cKDTree(np.vstack([center+[x,0] for x in (-1.,0.,1.)]))
 d,ids=tree.query(dst,k=148)
 shift=ids//len(tri)-1;ix=ids%len(tri)
 a,b,c=np.moveaxis(v[ix],2,0);p=dst[:,None,:]-a;p[:,:,0]-=shift
 b=b-a;c=c-a
 det=lambda x,y:x[...,0]*y[...,1]-x[...,1]*y[...,0]
 den=det(b,c)
 beta=det(p,c)/den;gamma=det(b,p)/den;alpha=1.-beta-gamma
 scores=np.minimum(alpha,np.minimum(beta,gamma));rows=np.arange(len(dst));choice=scores.argmax(1)
 peak=scores[rows,choice];assert peak.min()>-.00055,(peak.min(),dst[peak.argmin()])
 wt=np.stack([alpha[rows,choice],beta[rows,choice],gamma[rows,choice]],-1)
 ids=tri[ix[rows,choice]]
 return csr_matrix((wt.ravel(),(np.repeat(rows,3),ids.ravel())),shape=(len(dst),len(src)))
def cubic(u):
 a=u-np.floor(u)
 return np.stack([a*(-.5+a*(1.-.5*a)),1.+a*a*(-2.5+1.5*a),a*(.5+a*(2.-1.5*a)),a*a*(-.5+.5*a)],-1)
def interpolation(uv,n,m):
 x=uv[:,0]*n;y=uv[:,1]*m
 a=np.floor(x).astype(int)[:,None]+np.arange(-1,3)
 b=np.floor(y).astype(int)[:,None]+np.arange(-1,3)
 wt=cubic(y)[:,:,None]*cubic(x)[:,None,:]
 # Extrapolate beyond the edge for a centered vertical derivative.
 edge=np.clip(b,0,m);adj=2*edge-b
 out=b!=edge
 w1=wt*(1.+out[:,:,None]);w2=wt*(-1.*out[:,:,None])
 i1=(a%n)[:,None,:]+edge[:,:,None]*n
 i2=(a%n)[:,None,:]+adj[:,:,None]*n
 ids=np.concatenate([i1,i2],1).reshape(len(x),-1);weights=np.concatenate([w1,w2],1).reshape(len(x),-1)
 ret=csr_matrix((weights.ravel(),(np.repeat(np.arange(len(x)),ids.shape[1]),ids.ravel())),shape=(len(x),n*(m+1)))
 ret.eliminate_zeros();return ret
def apply_map(mat,x):
 if x.ndim==2:return mat@x
 t=x.shape[0]
 xx=x.reshape(t,-1,3).transpose(1,0,2).reshape(-1,t*3)
 return (mat@xx).reshape(-1,t,3).transpose(1,0,2)
def synthetic(k,n=104,m=22):
 h=skirt(k);q=h.q
 u=np.clip((1.021-h.uv[:,1])/(1.021-h.uv[:,1].min()),0.,1.)
 t=np.mod(np.arctan2(q[:,0],-q[:,1]-.021)/(2*np.pi),1.)
 u[u<1.e-5]=0.;u[u>1.-1.e-5]=1.
 # Bias the polar axis toward equal arc lengths around the full cloth.
 knots=np.arange(385)/384.
 estimate=[]
 for z in np.arange(.02,1.001,.09):
  ids=np.abs(u-z)<.052
  if ids.sum()<40:continue
  rad=length(q[ids,:2]+[.0,.021])
  row=np.interp(knots[:-1],t[ids],rad,period=1.)
  row=gaussian_filter1d(row,4.,mode='wrap')
  dr=np.roll(row,-1)-row
  estimate.append(np.sqrt((row*(2*np.pi/384.))**2+dr**2))
 d=gaussian_filter1d(np.median(estimate,0),9.,mode='wrap')
 arc=np.r_[0,np.cumsum(d)/d.sum()]
 tt=np.interp(t,knots,arc)
 uv=np.c_[tt,u]
 x,y=np.meshgrid(np.arange(n)/n,np.arange(m+1)/m)
 target=np.c_[x.ravel(),y.ravel()]
 a=retarget(uv,h.tri,target)
 b=interpolation(uv,n,m)
 reference=(a@q).reshape(m+1,n,3)
 ground=apply_map(a,h.v).reshape(len(time),m+1,n,3)
 residual=q-apply_map(b,reference.reshape(-1,3))
 angle=np.interp(x,arc,knots)*2*np.pi
 return NS(k=k,h=h,n=n,m=m,uv=uv,angle=angle,x=x,y=y,inmap=a,outmap=b,raw=reference,base=ground,residual=residual)
def stats(l):
 d=l.raw;H=length(np.roll(d,-1,axis=1)-d);V=length(np.diff(d,axis=0))
 c=H.sum(1)
 print('grid',l.k,l.n,l.m,'circumference',np.round(c[::3],3))
 for a,b in [('warp',V),('weft',H),('residual',length(l.residual))]:
  print(a,np.round(np.percentile(b*1000.,[0,1,5,50,95,99,100]),2))
 hem=l.h.contour[0];d=l.h.q[hem]
 alt=apply_map(l.outmap,l.raw.reshape((-1,3)))
 print('hits if no residual',len(selfhit(alt,l.h.tri)))
 a=length(l.h.q[l.h.edges[:,1]]-l.h.q[l.h.edges[:,0]])
 b=length(alt[l.h.edges[:,1]]-alt[l.h.edges[:,0]])
 print('length ratio',np.round(np.percentile(b/a,[0,1,5,50,95,99,100]),3))
if __name__=='__main__':
 for k in pair:stats(synthetic(k))
