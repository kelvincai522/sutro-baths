from support import *
def peaks(x,allowed,k=3):
 ids=np.flatnonzero(allowed)
 order=np.argsort(x[ids])[::-1]
 result=[]
 for idx in ids[order]:
  f=time[idx]
  if result and min(abs(f-t) for t,v in result)<2.:continue
  result.append((float(f),round(float(x[idx]),2)))
  if len(result)==k:break
 return result
def dynamics(a,hs):
 old=Actor()
 region=(time>=1020.)&(time<=1148.)
 for actor in [old,a]:
  print('OLD' if actor is old else 'NEW')
  v=metrics(actor)
  for j,col in [(12,9),(19,10)]: print('slack',j,peaks(-v[:,col],region))
  print('COM speed',peaks(length(v[:,11:14]),region),'COM acceleration',peaks(length(v[:,14:17]),region))
  print('COM horizontal acceleration',peaks(length(v[:,14:16]),region))
  for j in [10,11,12,17,18,19]:
   r=matrix(actor.q[:,j]);omega=Rotation.from_matrix(r[1:]@T(r[:-1])).as_rotvec()*96.
   speed=np.r_[0.,np.rad2deg(length(omega))]
   jerk=np.r_[0.,0.,np.rad2deg(length(np.diff(omega,axis=0)))*96.]
   print('joint',j,'speed',peaks(speed,region,2),'a',peaks(jerk,region,2))
def footprint(a,hs):
 for h in hs:
  print('----',h.key)
  low=(h.q[:,2]<-35.)&(h.weight>.82)
  lp=[]
  for i,f in enumerate(time):
   if f<=1020. or f>=1148.:continue
   v=h.v[i];gap=gaps(h,f,v)
   src=gaps(h,f,h.world[i])
   source_floor=src.min()
   if source_floor<.1:
    lp.append([f,gap.min(),source_floor,area(v,h.tri,gap,.2),area(h.world[i],h.tri,src,.2),area(v,h.tri,gap,1.),area(h.world[i],h.tri,src,1.)])
  lp=np.array(lp)
  print('plant gaps',np.round(lp[np.argmax(lp[:,1])],3),'area mean',np.round(np.mean(lp[:,3:],0),1))
  gaps_above=lp[lp[:,1]>.3]
  if len(gaps_above):print('air',np.round(gaps_above[:10,:3],2))
  v=h.v
  for k,sel in enumerate([h.toes[0],h.toes[1],h.toes[-1]]):
   index=sel[np.argmin(h.q[sel,2])];p=v[:,index]
   ds=length(p[1:]-p[:-1])*96.
   accel=length(np.diff(p,n=2,axis=0))*96.**2
   region=(time>=1020.)&(time<=1148.)
   print('toe',k,'speed',peaks(np.r_[0.,ds],region,2),'a',peaks(np.r_[0.,0.,accel],region,2))
def handcheck(a):
 distances(a,values=None,title='source')
 distances(a,values=lambda a,f:a.positions(f),title='candidate')
if __name__=='__main__':
 a,hs=candidates()
 dynamics(a,hs);footprint(a,hs);handcheck(a)
