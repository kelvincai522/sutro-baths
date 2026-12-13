"""Conforming refinement of only the steep, elevated patches in the measured triangle mesh."""
from ledges import *
from scipy import sparse
def ease(x,a,b):
 z=np.clip((x-a)/(b-a),0,1)
 return z*z*(3-2*z)
def area(p):
 x,y,z=p.T
 envelope=ease(x,-30,-19)*ease(x,36,22)*ease(y,103,114)*ease(y,139,129)*ease(z,16.8,18.6)*ease(z,29,26)
 return envelope
def neighbours(x,q):
 # Smooth the carrier normal on the original irregular survey, never the bedding detail.
 a,b=q[:,[0,1,2]].ravel(),q[:,[1,2,0]].ravel()
 w=1./(np.linalg.norm(x[a]-x[b],axis=1)+.136)
 mat=sparse.csr_matrix((w,(a,b)),shape=(len(x),len(x)))
 mat=mat+mat.T
 nsum=mat@np.ones(len(x))
 return sparse.diags(1/np.maximum(nsum,1.e-12))@mat
def halves(x,q,k,b):
 e01=q[:,[0,1]];e12=q[:,[1,2]];e20=q[:,[2,0]]
 e=np.sort(np.stack([e01,e12,e20],1).reshape(-1,2),axis=1)
 # Only divide an edge shared by the two participating triangles.
 keys,reverse,cnt=np.unique(e[:,0].astype('i8')*len(x)+e[:,1],return_inverse=True,return_counts=True)
 edges=np.column_stack([keys//len(x),keys%len(x)]).astype('i')
 aa,bb=edges.T
 diff=np.linalg.norm(x[bb]-x[aa],axis=1)
 center=(x[aa]+x[bb])/2
 weight=area(center)
 n=(k[aa]+k[bb])*.5
 steep=ease(n[:,2],1.,.5)
 span=(.224-.131*steep)*np.where(weight>.04,1.,1.38)
 flag=(diff>span)&(weight>0.)&(cnt==2)
 if not flag.any():return x,q,k,b
 look=np.full(len(aa),-1,'i');look[flag]=np.arange(len(x),len(x)+flag.sum())
 sub=look[reverse].reshape(-1,3)
 shapes=(sub>=0)@[1,2,4]
 a,c,d=q.T;u,v,w=sub.T
 # Triangles are oriented a,c,d. u,v,w lie on ac,cd,da respectively.
 book={
 0:[(a,c,d)],1:[(a,u,d),(u,c,d)],2:[(a,c,v),(v,d,a)],4:[(a,c,w),(c,d,w)],
 3:[(a,u,d),(u,c,v),(u,v,d)],5:[(a,u,w),(u,c,d),(u,d,w)],6:[(a,c,w),(w,c,v),(w,v,d)],
 7:[(a,u,w),(u,c,v),(w,v,d),(u,v,w)]}
 out=[]
 for i,tri in book.items():
  mask=(shapes==i)
  for face in tri:out.append(np.stack([item[mask] for item in face],axis=1))
 aa=aa[flag];bb=bb[flag]
 return np.r_[x,center[flag]],np.concatenate(out),np.r_[k,n[flag]],np.r_[b,(b[aa]+b[bb])*.5]
def patch():
 n=make_normals(X,Q);op=neighbours(X,Q)
 for _ in range(7):n=.27*n+.73*(op@n)
 n=unit(n)
 use=(area(X)>0)
 touched=use[Q].any(1)
 v=np.unique(Q[touched])
 index=np.searchsorted(v,Q[touched]).astype('i')
 x=X[v];k=n[v];b=L[v];q=index
 for _ in range(6):
  a=len(x)
  x,q,k,b=halves(x,q,k,b)
  print('Positions',len(x),'triangles',len(q),flush=True)
  if len(x)==a:break
 assert q.min()==0 and q.max()==len(x)-1 and len(x)<660000
 # Same orientation and boundary before and after.
 def border(f):
  edges=np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1)
  keys,num=np.unique(edges[:,0].astype('i8')*len(x)+edges[:,1],return_counts=True)
  assert num.max()==2
  return keys[num==1]
 origin=border(index)
 assert np.array_equal(origin,border(q))
 assert np.max(area(x[np.unique(np.r_[origin%len(x),origin//len(x)])]))<.000001
 np.savez(d/'bench.npz',x=x,q=q,k=unit(k),b=b,v=elevation['v'][v],source=elevation['orig'][touched],sourceLocal=np.flatnonzero(touched),fixed=v)
if __name__=='__main__':patch()
