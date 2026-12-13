"""Rehearsal. Keep the actor's eyes on the diver while he repositions one hand over the other."""
from response import *
from scipy.spatial import cKDTree
from neardeck import NEAR,named
@lru_cache(None)
def role(k):
 for series in ['deck','planks','saline','action','north','longpool']:
  L=json.load(open('geometry/perf/'+series+'.json'))['people']
  for i,q in enumerate(L):
   if q['seed']==k:return reload_pose(series,i)
def hands(b):
 src=np.load('geometry/people/'+b.key+'.npz')
 for j in [9,16]:
  mask=src['w'][:,j]>164
  v=src['v'][mask]
  yield b.loc(j)[:,None]+np.einsum('njk,mk->nmj',b.Q[:,j],(v-b.sk[j,0]))
def measure(b,detail=None):
 R,L=hands(b)
 if detail:
  i=abs(b.fr()-detail).argmin()
  for j,x in zip([9,16],[R,L]):
   print(j, 'carpal',b.loc(j)[i].round(4),'center',x[i].mean(0).round(4),'points',x.shape[1],'avg axis',unit(x[i].mean(0)-b.loc(j)[i]).round(4))
   print('palm',np.linalg.svd(x[i]-x[i].mean(0),full_matrices=False)[2][2].round(4))
  d=cKDTree(R[i]).query(L[i])[0]
  print('near vertices',np.sum(d<.0025),'of',len(d),'closest',round(1000*d.min(),3))
 return np.array([cKDTree(r).query(l)[0] for r,l in zip(R,L)])
if __name__=='__main__':
 for k in (556,557,558,559):
  b=role(k)
  a=sample(b,(np.arange(776,843,4)-1)/24.)
  print(k,b.key,len(b.t),b.fr()[[0,-1]])
  d=measure(a,808 if k in [557,558] else None)
  print('distance',np.min(d)*1000,'mm')
def backed(k=557):
 b=role(k).clone()
 t=b.t
 w=bump(t,25.8,26.312,56.,56.9)
 phase=(.0078*sin(1.73*t+.4)+.003*sin(3.678*t+.28))
 height=.0121*pulse(t,34.16,.313)+.0066*sin(t*1.646)
 # Orthogonalized palm planes, with the upper palm laid over the lower.
 q=b.clone()
 for s,j in [(1,9),(-1,16)]:
  h=b.loc(j)
  off=v3(phase+.006*sin(t*1.263)+s*.0073,-.005*cos(t*1.732)+s*(-.02087),height+.0067*sin(t*2.1408)+s*.018364)
  mat=Ry(-6.11+1.738*sin(t*2.1704))@Rz(-2.8*cos(t*1.872))
  # Center the arms as a pair. Keep the shape consistent during a breath.
  pt=mv(mat,h+off)
  q.reach(s,pt,v3(s*.67,.17,-1),shrug=10,spin=-11,hand=mat@b.Q[:,j]@trans(b.corr[j]))
 return b.blend(q,w,include=[6,7,8,9,13,14,15,16],root=False)
def clearance(q,i):
 R,L=hands(q)
 m=np.array([0,-.846,.533])
 V=np.array([[1,0,0],[0,.533,.846]])
 a=R[i];b=L[i]
 near,ix=cKDTree(b@V.T).query(a@V.T,k=8)
 depth=(a[:,None]-b[ix])@m
 print(q.fr()[i],np.percentile(depth[near<.002]*1.e3,[0,1,5,25]),np.percentile(depth[near<.004]*1.e3,[0,1,5,25]))
if __name__=='__main__':
 a=backed()
 b=sample(a,(np.arange(744,862,2)-1)/24)
 d=measure(b,808)
 print('mean separation',np.percentile(d.min(1)*1000,[0,50,90,100]))
 for i in [0,12,23,32,40,48,57]:clearance(b,i)
def fingerbasis(k,j,side=1):
 src=np.load('geometry/people/'+k.key+'.npz')
 v0=src['v'][src['w'][:,j]>197]-k.sk[j,0]
 v=v0@k.corr[j].T
 hand=-unit(k.corr[j]@k.B[j])
 axis=unit(v[v[:,2]<max(-.188,np.percentile(v[:,2],4.))].mean(0))
 norm=np.linalg.svd(v-v.mean(0),full_matrices=False)[2][2]
 if norm[0]*side<0:norm*=-1
 return np.column_stack((axis,unit(np.cross(norm,axis)),unit(np.cross(axis,np.cross(norm,axis)))))
def shade(k=556):
 b=role(k).clone()
 t=b.t
 m=bump(t,31.976,32.91,34.334,35.14)
 a=b.clone()
 s=-1
 j=16
 palm=fingerbasis(b,j,1)
 # The right hand shades the eyes as the swimmer leaps from the board.
 aim=unit([.893,-.356,.141]);n=unit([-.08,-.06,-1.])
 tx=unit(np.cross(n,aim))
 desired=np.stack((aim,tx,unit(np.cross(aim,tx))),axis=1)
 w=b.Q[:,5]@Rz(2.74*np.sin(4.83*t))@Ry(1.1*np.cos(5.14*t))
 wrist=b.loc(5)+mv(w,v3(-.1445,-.2359,.0522+.002*sin(3.672*t+.312)))
 distance=np.linalg.norm(wrist-b.loc(14),axis=1)
 # Reach to just above the brow by way of a point in front of the shoulder.
 arc=4.*m*(1.-m)
 loc=m[:,None]*wrist+(1.-m[:,None])*b.loc(16)+v3(-.089,-.244,-.038)*arc[:,None]
 pole0=project(b.loc(15)-b.loc(14),unit(b.loc(16)-b.loc(14)))
 pole1=v3(-1.,.314,-.46)
 pole=unit(pole0)*(1.-m[:,None])+pole1*m[:,None]
 a.reach(s,loc,pole,lift=4.*m,shrug=5.*m,spin=7.*m,hand=w@Ry(-3.5)@Rz(21.8)@Rx(.712)@desired@palm.T)
 # Interpolate relaxed wrist angles in the local forearm coordinates.
 old=trans(b.Q[:,15])@b.Q[:,16]
 new=trans(a.Q[:,15])@a.Q[:,16]
 a.Q[:,16]=a.Q[:,15]@slerp(old,new,ease(m,.3,1.))
 if __name__=='__main__':
  coords=list(hands(a))[1]
  eye=mv(trans(b.Q[:,5])[:,None],coords-b.loc(5)[:,None])
  print('reach distance',distance[m>.5].min(),distance[m>.5].max(),'vs',b.length[14]+b.length[15])
  print('wrist location',np.linalg.norm(wrist-a.loc(16),axis=1)[m>.3].max())
  print('hand',eye[m>.5].min((0,1)).round(4),eye[m>.5].max((0,1)).round(4))
  w0=unit(mv(a.Q[:,15],a.B[15]))
  out=unit(mv(a.Q[:,16],a.B[16]))
  ang=np.arccos((w0*out).sum(1))/deg
  print('wrist angle',np.percentile(ang[m>.5],[0,50,100]))
 items=[13,14,15,16]
 return b.blend(a,ease(m,.002,.226),include=items,root=False)
if __name__=='__main__':
 a=shade()
def checkmano(b,a=760,z=853):
 src=np.load('geometry/people/'+b.key+'.npz')
 q=sample(b,(np.arange(a,z+1)-1)/24)
 _,L=hands(q)
 cols0=np.flatnonzero((src['w'][:,5]>131))
 v=src['v'][cols0]-b.sk[5,0]
 h=mv(trans(q.Q[:,5])[:,None],L-q.loc(5)[:,None])
 gap=cKDTree(v).query(h)[0].min(1)*1000
 i=gap.argmin()
 j=16
 disp=lambda k:np.linalg.norm(np.diff(k,axis=0),axis=-1)*24
 print('Hand to head clearance in mm',q.fr()[i],gap.min().round(2),'closest',v[cKDTree(v).query(h[i])[1][cKDTree(v).query(h[i])[0].argmin()]].round(3))
 print('wrist max m/s',disp(q.loc(j)).max().round(3),'elbow',disp(q.loc(j-1)).max().round(3),'palm max',disp(L.mean(1)).max().round(3))
 print('tip approx hand',np.round(h[abs(q.fr()-807).argmin()].mean(0),3))
if __name__=='__main__':checkmano(shade())
def binding(k,b,bones):
 x=b.export()
 local=x['local'][:,bones]
 fr=x['fr']
 src=role(k).export()
 ref=src['local'][:,bones]
 local*=(np.sign((local*ref).sum(-1,keepdims=True)))
 mask=(fr<605)|(fr>1415)
 assert np.max(abs(local[mask]-ref[mask]))<1.e-6
 key=b.key
 names=np.load('geometry/people/'+key+'.npz')['bones'][bones]
 print('REVISED',k,names,len(fr))
 np.savez(NEAR/('joint%d.npz'%k),fr=fr,local=local,ref=ref,names=names)
if __name__=='__main__':
 binding(556,shade(),[13,14,15,16])
 binding(557,backed(),[6,7,8,9,13,14,15,16])
