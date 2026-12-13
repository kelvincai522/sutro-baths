from walk import *
from scipy.ndimage import gaussian_filter1d
@lru_cache(None)
def planks():
 d=deck()
 return np.unique(np.c_[d.min(1),d.max(1)[:,:2]],axis=0)
def floor_xy(points,k):
 x=points[...,0];y=points[...,1]
 floor=np.full(x.shape,1.2288)
 center=24.88 if k==496 else 24.025
 for left,bottom,z,right,top in planks():
  if bottom>center+.21 or top<center-.21 or right<27.8 or left>33.:continue
  ok=(x>left-.008)&(x<right+.008)&(y>bottom-.007)&(y<top+.007)
  floor[ok]=np.maximum(floor[ok],z)
 return floor
def pads(p,j):
 m=p.m;k=p.k
 use=(m.w[:,j]>.82)&((m.p[:,2]-m.sk[j,0,2])<-.033)
 ids=np.flatnonzero(use)
 q=m.p[ids]-m.sk[j,0]
 v=world(m,m.v[:,ids])
 gaps=v[:,:,2]-floor_xy(v,k)
 low=gaps.min(1)
 ankle=m.joints[:,j]
 source=world(m,ankle);W=m.matrix[:,:3,:3]
 R=p.oldr[:,j]
 pitch=np.rad2deg(np.arctan2(R[:,2,1],R[:,2,2]))
 phases=[];state=(low<.0078)
 lefts=np.flatnonzero(state&np.r_[True,~state[:-1]])
 rights=np.flatnonzero(state&np.r_[~state[1:],True])
 for a,b in zip(lefts,rights):
  if b-a<21:continue
  if a==0 or b==len(time)-1:continue
  center=a+int(.42*(b-a))
  first=np.flatnonzero((pitch[a:center+1]>-2.6))
  end=np.flatnonzero((pitch[center:b+1]>3.8))
  on=time[a+first[0]] if len(first) else time[a]+1.5
  off=time[center+end[0]] if len(end) else time[b]-4.
  phases.append((time[a],on,off,time[b]))
 return NS(j=j,m=m,k=k,ids=ids,q=q,low=low,w=m.w[ids,j],source=source,W=W,R=R,pitch=pitch,phases=phases)
def stance(p,h,weight):
 f=p.f;k=p.k;j=h.j
 bank=np.zeros(len(f));load=bank.copy();center=bank.copy();front=bank.copy()
 target=h.source+weight[:,None]*(gaussian_filter1d(h.source,2.62,axis=0)-h.source)
 current=h.W@h.R
 base_pitch=-.35 if k==496 else -.114
 neutral=h.R@X(-h.pitch+base_pitch)
 for a,b,c,d in h.phases:
  strength=arc(f,a-1.5,a+.5,d-.66,d+1.05)
  flat=arc(f,b-.5,b+1.17,c-1.95,c+.53)
  bank+=flat
  load+=strength
  center+=arc(f,a,a+3.7,d-4.8,d-.9)
  front+=np.exp(-((f-a-2.1)/2.65)**2)
 pitch=h.pitch+weight*(gaussian_filter1d(h.pitch,2.33)-h.pitch)
 foot=h.R@X((pitch-h.pitch)+bank*(-pitch+base_pitch)*weight)
 for a,b,c,d in h.phases:
  u=(f>=b+1.)&(f<=c-1.)
  press=arc(f,a-1.73,a+.29,d-.19,d+1.84)*weight
  if not u.any():continue
  tip=xyz(.0,.023-(.195 if k==496 else .185)*ramp(f,b+.5,c-1.),-.079 if k==496 else -.069)
  rest=move(h.W@neutral,tip)
  base=xyz(.0,-.105,-.079 if k==496 else -.069)
  stable=h.source+move(current,base)-move(h.W@neutral,base)
  stable_fix=np.median(stable[u,:2],axis=0)
  track=stable_fix+rest[:,:2]-move(h.W@foot,tip)[:,:2]
  target[:,:2]+=(track-target[:,:2])*press[:,None]
 h.foot=foot;h.target=target;h.load=np.clip(load,0.,1.);h.center=center;h.front=front;h.active=weight
 return h
def support(p,h,shin):
 n=len(p.f)
 gaps=np.full(n,np.inf)
 for w in np.unique(h.w):
  ids=np.flatnonzero(h.w==w)
  r=h.W@matrix(P._mix(quaternion(shin),h.foot,w))
  pos=h.target[:,None,:]+h.q[ids]@T(r)
  floor=floor_xy(pos,h.k)
  gap=(pos[:,:,2]-floor).min(1)
  gaps=np.minimum(gaps,gap)
 dz=-gaps+.00017
 dz=np.maximum(dz*h.load,dz)
 touch=np.where((dz>0.)&(time>145.)&(time<214.),1.,h.active)
 goal=h.target.copy();goal[:,2]+=dz*touch
 return goal
def feet(p):
 f=p.f;full=arc(f,145.,147.8,210.5,214.)
 pads0={j:stance(p,pads(p,j),full) for j in [12,19]}
 left,right=pads0.values()
 lateral=.0073*(left.center-right.center)
 weight=-.0032*(left.front+right.front)-.0015*(left.center+right.center)
 travel=xyz(lateral,.0018*(left.front-right.front),weight)*arc(f,145.,151.,207.,214.)[:,None]
 p.loc+=move(p.root,travel)+full[:,None]*(gaussian_filter1d(p.loc,2.32,axis=0)-p.loc)
 for j,h in pads0.items():
  thigh=j-2
  a=p.oldp[:,j-1]-p.oldp[:,thigh];b=p.oldp[:,j]-p.oldp[:,j-1]
  n=unit(a+b)
  pole=unit(a-dot(a,n)[:,None]*n)
  pole=unit(pole+full[:,None]*(gaussian_filter1d(pole,2.25,axis=0)-pole))
  shin=p.oldr[:,j-1]
  for _ in range(3):
   goal=support(p,h,shin)
   ray=move(T(p.root),goal-p.loc)/p.scale-p.oldp[:,thigh]
   u,v=P._hinge(*p.lengths[thigh:j],ray,pole)
   shin=basis(v,u)@T(basis(b,a))@p.oldr[:,j-1]
  upper=basis(u,-v)@T(basis(a,-b))@p.oldr[:,thigh]
  p.set(thigh,T(p.oldr[:,0])@upper)
  p.set(j-1,T(upper)@shin)
  p.set(j,T(shin)@h.foot)
  p.audit['foot '+str(j)]=h
  p.audit['slack '+str(j)]=p.lengths[thigh:j].sum()-length(ray)
def show(a):
 p=a.p;k=p.k
 for j in [12,19]:
  h=p.audit['foot '+str(j)]
  print(k,j,h.phases)
  v=np.stack([a.skin(f,h.ids,world=True) for f in time])
  floor=floor_xy(v,k);gaps=(v[:,:,2]-floor)*1.e3;minimum=gaps.min(1)
  sel=(time>=149.)&(time<=210.)
  print('min',round(float(minimum[sel].min()),3),'slack',round(float(p.audit['slack '+str(j)][sel].min())*1.e3,2))
  speeds=[];motion=[]
  for f in np.arange(148.,207.,.25):
   i=I(f);sub=(gaps[i]<.7)&(gaps[i-1]<.7)
   if sub.any():speeds.append([f,length(v[i,sub,:2]-v[i-1,sub,:2]).mean()*4.*1.e3])
  speeds=np.array(speeds)
  print('slips',np.round(np.percentile(speeds[:,1],[50,90,95,99,100]),2),'peak',speeds[np.argmax(speeds[:,1])])
  if j==12:other=minimum
  else:
   floor_gap=np.minimum(other,minimum)
   print('pair',np.round(np.percentile(floor_gap[sel],[0,25,50,90,95,100]),2))
if __name__=='__main__':
 from motion import candidate
 for k in pair:show(candidate(k,legs=True))
