from fingers import *
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve

joints={
 496:np.array([
   [[96.,-33.,-23.],[130.,-35.,-21.],[152.,-38.,-14.]],
   [[97.,-9.,-18.],[137.,-8.,-17.],[161.,-8.,-11.]],
   [[94.,12.,-14.],[132.,16.,-11.],[155.,16.,-5.]],
   [[85.,28.,-5.],[111.,32.,-2.],[130.,33.,7.]]]),
 497:np.array([
   [[87.,-26.,-17.],[119.,-28.,-15.],[142.,-29.,-9.]],
   [[88.,-4.,-13.],[125.,-2.,-11.],[148.,-2.,-5.]],
   [[86.,15.,-11.],[120.,19.,-7.],[141.,20.,1.]],
   [[77.,30.,-2.],[102.,34.,2.],[119.,35.,10.]]])}
thumbs={
 (496,1):[[27.,-34.,-3.],[52.,-49.,1.],[79.,-69.,11.]],
 (496,-1):[[26.,-33.,-4.],[50.,-52.,0.],[70.,-77.,7.]],
 (497,1):[[25.,-28.,1.],[51.,-43.,4.],[73.,-59.,14.]],
 (497,-1):[[24.,-28.,0.],[47.,-48.,2.],[69.,-69.,10.]]}
def swivel(q,p,r,w):
 d=q-p;v=P._q(r);v*=np.where(v[:,:1]<0.,-1.,1.)
 a=1.+(v[:,0:1]-1.)*w
 b=v[:,None,1:]*w[None,:,None]
 k=np.cross(b,d)
 return q+(2./(a*a+dot(b,b)))[:,:,None]*(a[:,:,None]*k+np.cross(b,k))
def partition(h):
 # Solve a scalar field over each web. Each free fingertip is a rigid patch.
 q=h.q;t,y,z=q.T
 dist=(t>=109. if h.k==496 else t>=100.)
 digits=sorted(components(h,dist),key=lambda x:y[x].mean())
 assert len(digits)==4
 ix=np.full(len(t),-1)
 for i,g in enumerate(digits):ix[g]=i
 a,b=h.edge.T
 values=1./np.maximum(2.5,length(q[a]-q[b]))
 G=csr_matrix((values,h.edge.T),shape=(len(q),len(q)));G=G+G.T
 L=diags(np.asarray(G.sum(1)).ravel())-G
 M=joints[h.k][:,0,1:]
 score=length(q[:,None,1:]-M[None,:,:])
 guess=np.exp(-.5*(score/8.5)**2)
 guess/=guess.sum(1,keepdims=True)
 base=.09*ramp(t,100. if h.k==496 else 91.,75.)
 weights=np.zeros((len(t),4))
 free=ix<0;known=~free
 weights[known]=np.eye(4)[ix[known]]
 A=L+diags(base)
 weights[free]=spsolve(A[free][:,free],base[free,None]*guess[free]-A[free][:,known]@weights[known])
 assert np.abs(weights.sum(1)-1.).max()<1.e-6
 thumb=ramp(-y+.44*z-.24*(t-50.),16. if h.k==496 else 12.,54. if h.k==496 else 49.)
 thumb*=ramp(t,16.,44.)*ramp(t,132.,107.)
 return thumb,weights*(1.-thumb[:,None])
def cues(h,f,travel):
 get=lambda t:np.interp(t,time,travel)
 phase=1.73*h.s+.95*(h.k-496)
 u=get(f)
 forward=ramp(-u,.055,.213 if h.k==496 else .178)
 back=ramp(u,.0,.081)
 roll=np.tanh(26.*(get(f+.6)-get(f-.6)))
 beat=lambda c,w:np.exp(-((f-c)/w)**2)
 if h.k==497:
  speak=(.83*beat(159.,4.5)+.44*beat(187.,4.3) if h.s==1 else beat(148.,5.)+.44*beat(175.5,4.5))
 else:
  speak=(.67*beat(170.,5.7)+.38*beat(197.,6.4) if h.s==1 else .48*beat(156.,4.9)+.47*beat(186.,5.4))
 close=.33+.28*forward+.25*back+.15*roll+.105*np.cos(.263*f+phase)+.073*np.sin(.55*f-1.24*phase)
 if h.k==496:close+=.052
 close=np.clip(close-.19*speak,.03,1.)
 return close,speak,roll
@lru_cache(None)
def bend(k,s):
 h=palm(k,s)
 t,y,z=h.q.T
 web,masks=partition(h)
 f=time
 travel=h.m.joints[:,h.j,1]
 rates=cues(h,f,travel)
 close,speak,roll=rates
 out=np.zeros((len(time),len(t),3))
 use=web>0.
 q=h.q[use];w=web[use]
 a,b,c=np.array(thumbs[k,s])
 far=ramp((q-c)@unit(c-b),-7.,6.)
 near=ramp((q-b)@unit(c-b),-17.,18.)
 swing=(7.8 if s>0 else 10.4)+2.6*close-4.5*speak+1.1*roll
 opp=(3.9 if s>0 else 5.)+1.7*close-2.4*speak
 ip=7.+9.*close-3.1*speak
 p=swivel(q,c,Z(.81*ip)@Y(-.39*ip),far*w)
 p=swivel(p,b,Z((7.2 if s>0 else 9.3)+.35*ip)@X(-.26*ip),near*w)
 p=swivel(p,a,Z(swing)@X(-opp)@Y(-.45*opp),w)
 out[:,use]=p-q
 for i,group in enumerate(masks.T):
  a,b,c=joints[k][i]
  mask=(group>1.e-7)&(t>a[0]-16.)
  q=h.q[mask]
  first,approach,_=cues(h,f-.32*i,travel)
  second,_,_=cues(h,f-.38*i-.48,travel)
  last,_,_=cues(h,f-.42*i-.92,travel)
  curl=(9.,12.,14.,12.)[i]+(11.,13.,14.,15.)[i]*first
  bend=(6.,8.2,10.,9.)[i]+(13.,15.,17.,18.)[i]*second
  end=(3.,4.,4.8,4.)[i]+(6.,7.,8.,9.)[i]*last
  lead=(1.,.41,.16,.22)[i]*approach
  curl-=8.3*lead;bend-=5.*lead;end-=2.*lead
  loft=ramp(-travel,.006,.193)
  curl*=.49+.22*loft
  bend*=.51+.24*loft
  end*=.4+.23*loft
  yaw=(6.8,1.9,-2.3,-7.3)[i]*(.86+.28*first-.29*approach)
  p=swivel(q,c,Y(-end),ramp(q[:,0],c[0]-6.,c[0]+6.))
  p=swivel(p,b,Y(-bend),ramp(q[:,0],b[0]-7.,b[0]+8.))
  p=swivel(p,a,Z(yaw)@Y(-curl),ramp(q[:,0],a[0]-15.,a[0]+14.))
  out[:,mask]+=(p-q)*group[None,mask,None]
 out*=ramp(t,32.,48.)[None,:,None]
 knots=ct.CDLL(str(sw/'knots.so'))
 knots.relax.argtypes=[integer,integer,integer,ptr,ptr,ptr,ptr]
 knots.relax.restype=None
 refs=cast(h.q);links=cast(h.edge,'i');mob=cast(ramp(t,34.,48.))
 knots.relax(len(out),len(t),len(links),addr(refs),addr(links),addr(mob),addr(out))
 return h,out
def inspect(k,s):
 h,out=bend(k,s)
 q=h.q;t,y,z=q.T
 frames=np.arange(145.,214.01,.75)
 use=(time>=145.)&(time<=214.)
 shift=np.max(length(out[use]),axis=(0,1))
 print(k,s,'max shift mm',round(shift,2))
 a,b=h.edge.T
 delta=out[use]+q
 ratio=length(delta[:,a]-delta[:,b])/length(q[a]-q[b])[None,:]
 print('edge change',np.round(np.percentile(ratio,[0,.5,5,50,95,99.5,100]),3))
 hits=[]
 for f in frames:
  i=I(f);v=out[i]+q
  h0=selfhit(v,h.tri)
  if len(h0):hits.append([f,len(h0)])
 print('self contacts',cluster(hits,.75),'baseline',len(selfhit(q,h.tri)))
 print('thumb min/max',np.round(np.stack([(q+out[use])[:,y.argmin()].min(0),(q+out[use])[:,y.argmin()].max(0)]),1))
 if hits:
  f=hits[len(hits)//2][0];v=out[I(f)]+q
  hh=selfhit(v,h.tri);pairs=h.tri[hh];p=q[pairs].mean(2)
  print('example',f,np.rint(p[::max(1,len(p)//2)][:2]).astype(int))
if __name__=='__main__':
 for k in pair:
  for s in (1,-1):inspect(k,s)
