from sash import *
library=ct.CDLL(str(sw/'band.so'))
library.sweep.argtypes=[integer,integer,ptr,integer,ptr,integer,ptr,ptr,ptr];library.sweep.restype=None
def ray(h,trial,origin):
 m=h.m
 sel=(m.g==209)&(m.p[m.tri,2].min(1)<.26)&(m.p[m.tri,2].max(1)>-.16)
 tri=cast(m.tri[sel],'i')
 x=cast(trial);result=np.empty_like(x)
 o=cast(origin)
 library.sweep(len(time),len(m.p),addr(m.v),len(tri),addr(tri),x.shape[1],addr(x),addr(o),addr(result))
 return np.moveaxis(result,2,0)
def local_fit(q,theta,sigma=.013):
 tree=cKDTree(q)
 data=tree.sparse_distance_matrix(tree,3.6*sigma,output_type='coo_matrix').tocsr()
 for i in range(len(q)):
  sl=slice(data.indptr[i],data.indptr[i+1]);ii=data.indices[sl]
  d=data.data[sl]/sigma
  x=.18*np.sin(theta[ii]-theta[i])/sigma
  z=(q[ii,2]-q[i,2])/sigma
  G=np.stack([np.ones_like(x),x,z],1)
  w=np.exp(-.5*d*d)
  M=G.T*w
  data.data[sl]=np.linalg.solve(M@G+np.diag([.0,.00001,.00001]),M)[0]
 return data
def tighten(k,margin=.0038,lower=.0045,end=.115,begin=.039):
 h=bands(k);m=h.m
 waist=h.contour[-1];base=m.base[h.reps]
 origin=np.array([0.,-.027,0.])
 theta=np.arctan2(base[:,0],-base[:,1]-.027)
 top=np.interp(theta,theta[waist],base[waist,2],period=2.*np.pi)
 drop=top-base[:,2]
 amount=ramp(drop,end,begin)
 ids=np.flatnonzero(amount>0.)
 src=h.v[:,ids]
 # Use a smooth parameterization of waist rotation and torso elongation.
 # The neighbouring panels have different shape corrections in the source.
 t=np.arctan2(src[:,:,0],-src[:,:,1]-.027)-theta[ids]
 t=(t+np.pi)%(2.*np.pi)-np.pi
 dz=src[:,:,2]-base[ids,2]
 q=base[ids]
 d=cKDTree(q).sparse_distance_matrix(cKDTree(q),.092,output_type='coo_matrix').tocsr()
 d.data=np.exp(-.5*(d.data/.027)**2)
 d=d.multiply(1./np.asarray(d.sum(1))).tocsr()
 angle=theta[ids]+(d@t.T).T
 height=q[:,2]+(d@dz.T).T
 n=np.stack([np.sin(angle),-np.cos(angle),angle*0.],-1)
 raypoint=n.copy();raypoint[:,:,2]=height
 r,slope,r0=ray(h,raypoint,origin)
 assert np.all(r>.09),np.nonzero(r<=.09)
 cover=margin+lower*ramp(drop[ids],.003,.029)
 # Account for the slope of the torso under the belt.
 clearance=cover[None,:]
 curve=local_fit(q,theta[ids])
 fit0=(curve@(r+clearance).T).T
 safe=r+.0027/np.maximum(.39,slope)
 short=np.maximum(0.,safe-fit0)
 # Smooth positive corrections across the adjoining stitched panels.
 strain=np.zeros_like(r)
 tree=cKDTree(q)
 for j in np.flatnonzero(short.max(0)>.00001):
  ii=tree.query_ball_point(q[j],.047)
  width=.0145
  weight=np.exp(-.5*(length(q[ii]-q[j])/width)**2)
  strain[:,ii]=np.maximum(strain[:,ii],short[:,j,None]*weight)
 r=fit0+strain
 clearance=0.
 fit=origin+n*(r+clearance)[...,None]
 fit[:,:,2]=height
 return h,ids,(fit-src)*amount[ids][None,:,None]
def diagnostics(h,ids,d):
 m=h.m
 tri=colliders(h.k)['pants']
 torso=m.tri[(m.g==209)&(m.p[m.tri,2].min(1)<.21)&(m.p[m.tri,2].max(1)>-.125)]
 print('k',h.k,'select',len(ids),'max delta',round(length(d).max()*1e3,2))
 top=h.contour[-1];gaps=[];flip=[];hits=[];selfs=[];ratio=[]
 f0=h.tri[(h.uv[h.tri,1].min(1)>1.009)]
 fore=h.tri[(h.uv[h.tri,1].max(1)>.864)]
 ref=h.m.base[h.reps][f0]
 def size(v):
  return np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
 for f in np.arange(145.,214.01,1.):
  i=I(f);v=h.v[i].copy();v[ids]+=d[i]
  n=size(v[f0]);r=v[f0].mean(1)+[.0,.027,.0]
  cos=dot(n[:,:2],r[:,:2])/length(n)/length(r[:,:2])
  flip.append((f,np.sum(cos<0)))
  ratio.append(length(n)/length(size(ref)))
  body=m.v[i,torso]
  hits.append((f,len(collision(v[fore],body))))
  selfs.append((f,len(selfhit(v,fore))))
  gaps.append(near(v[top],body)[0])
 print('top gap mm',np.round(np.percentile(np.array(gaps)*1e3,[0,1,5,50,95,99,100]),2),'flip',np.max(flip,0)[1],'area ratio',np.round(np.percentile(ratio,[0,1,50,99,100]),3))
 print('top hits',cluster(hits,1.),'self',cluster(selfs,1.))
if __name__=='__main__':
 for k in pair:diagnostics(*tighten(k))
