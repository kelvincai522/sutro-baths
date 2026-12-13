from soften import *
def frame(v):
 a,b,c=np.moveaxis(v,-2,0)
 x=unit(b-a);n=unit(np.cross(x,c-a));y=np.cross(n,x)
 return np.stack([x,y,n],-1)
def beads(h,d):
 k=h.k;m=h.m;wet=mesh(k,True)
 ids=[x for x in wet.parts if wet.w[x,h.j].mean()>.95]
 center=np.array([wet.p[g].mean(0) for g in ids])
 orig=m.p[h.ids]
 gaps,close,idx=near(center,orig[h.tri])
 if gaps.max()>.001:print('bead baseline gap',gaps.max())
 tri=h.tri[idx]
 base=orig[tri]
 a,b,c=np.moveaxis(base,1,0);n=np.cross(b-a,c-a);div=dot(n,n)
 u=dot(np.cross(close-a,c-a),n)/div
 v=dot(np.cross(b-a,close-a),n)/div
 weight=xyz(1.-u-v,u,v)
 placed=base[None]+d[:,tri]
 offset=(placed*weight[None,:,:,None]).sum(2)
 spin=frame(placed)@T(frame(base))
 allids=np.concatenate(ids)
 changes=[]
 for i,g in enumerate(ids):
  p=wet.p[g]
  p1=offset[:,i,None]+(p-close[i])@T(spin[:,i])
  changes.append(p1-p)
 y=np.concatenate(changes,1)
 return allids,y
def deformation(k,s):
 h,d=bend(k,s)
 d=.001*d@h.axes.T
 active=fade(time,145.,{(497,1):148.28,(496,-1):148.91}.get((k,s),150.),208.75,214.)[:,None,None]
 return h,d*active,d
def write(k):
 a=candidate(k,legs=True)
 p=player(k);arms(p,np.ones_like(time));extended=Actor(k,p)
 body=[];trim=[];prior=[]
 for s in [1,-1]:
  h,d,dry=deformation(k,s)
  def add(which,ix,change,where):
   keep=np.abs(change).max((0,2))>1.e-9
   local=change[:,keep];ids=ix[keep]
   w=mesh(k,where).w[ids,h.j]
   mixed=np.abs(local[:,w<.999]).max(initial=0.)
   print(k,s,'detail' if where else 'hand','count',len(ids),'mixed',round(mixed*1.e3,4))
   which.append((ids,local@T(a.A[:,h.j])))
  add(body,h.ids,d,False)
  ti,tv=beads(h,d);add(trim,ti,tv,True)
  prior.append((h.ids,dry@T(extended.A[:,h.j])))
 data={}
 for key,entries in [('body',body),('beads',trim),('extended',prior)]:
  data[key+'ids']=np.concatenate([i for i,v in entries]).astype('i')
  data[key]=np.concatenate([v for i,v in entries],axis=1).astype('f')
  assert np.isfinite(data[key]).all()
 np.savez(sw/('flex%d.npz'%k),**data)
@lru_cache(None)
def skin(k):
 return load('flex%d'%k)
@lru_cache(None)
def touched(k):
 m=copy.copy(revised(k));m.v=np.array(m.v)
 table=skin(k)
 m.v[:,table.bodyids]+=table.body
 return m
def inspect(k):
 from tailor import solve
 l,q,v=solve(k,'pass1')
 m=touched(k)
 tri=colliders(k)['pants']
 for s in [1,-1]:
  h=palm(k,s);a=arm_data(m,s);rows=[]
  for f in np.arange(149.,209.51,.5):
   i=I(f);hand=m.v[i,h.ids]
   g,_,_=signed(v[i],l.h.tri,hand)
   d,_,_=near(hand,m.v[i,tri])
   t=h.q[:,0];y=h.q[:,1]
   rows.append([f,g.min(),g[t>118].min(),g[y<-55].min(),d.min()])
  r=np.array(rows)
  print(k,s,'minimum times',r[np.argmin(r[:,1:],axis=0),0],'contact mm',np.round(np.percentile(r[:,1:]*1e3,[0,10,50,100],axis=0),1))
if __name__=='__main__':
 for k in pair:write(k)
 for k in pair:inspect(k)
