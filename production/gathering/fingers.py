from stitches import *
import footboard as B
from scipy.sparse.csgraph import connected_components
def palm(k,s):
 m=mesh(k);j=9 if s>0 else 16
 root=m.sk[j,0]
 axes=B._palm_axes(628,s)
 # Across the hand from index to little finger. Depth into the palm.
 axes[:,1]*=-s
 ids=np.flatnonzero(m.w[:,j]>.8)
 q=(m.p[ids]-root)@axes*1e3
 tri,where=topology(m,ids);e=edges(tri)
 return NS(k=k,s=s,m=m,j=j,root=root,axes=axes,ids=ids,q=q,tri=tri,edge=e)
def components(h,mask):
 ix=h.edge[mask[h.edge].all(1)]
 G=graph(len(h.ids),ix)
 n,lab=connected_components(G)
 return [np.where(lab==v)[0] for v,w in Counter(lab[mask]).items() if w>2]
def ring(h,level):
 q=h.q;t=q[:,0]
 edge=h.edge;ta,tb=t[edge.T]
 hit=((ta<level)&(tb>=level))|((tb<level)&(ta>=level))
 a,b=edge[hit].T
 z=(level-t[a])/(t[b]-t[a])
 pts=q[a]+z[:,None]*(q[b]-q[a])
 # Group by connectivity toward the fingertips.
 labels=np.full(len(q),-1,'i')
 for i,sel in enumerate(components(h,t>=level)):labels[sel]=i
 ids=np.maximum(labels[a],labels[b])
 return sorted([pts[ids==i] for i in np.unique(ids)],key=lambda x:x[:,1].mean())
def chart(h):
 q=h.q;t,y,z=q.T
 print(h.k,h.s,len(q),'range',np.rint(q.min(0)),np.rint(q.max(0)),'pose err',np.round(length(h.m.bind[:,h.ids]-h.m.p[h.ids]).max(1)*1e3,3))
 for level in range(30,190,10):
  row=ring(h,level)
  print(level,' '.join('%d:(%d,%d)'%(len(rs),*np.rint(rs.mean(0)[1:]).astype(int)) for rs in row))
 print('thumb',[(int(h.ids[i]),np.rint(q[i]).astype(int).tolist()) for i in [t.argmax(),y.argmin(),y.argmax(),z.argmin(),z.argmax()]])
if __name__=='__main__':
 for k in pair:chart(palm(k,1))
