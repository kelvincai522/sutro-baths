from waist import *
def fit(k,margin=.0038,lower=.0045,verbose=True):
 h,ids,d=tighten(k,margin,lower)
 m=h.m
 torso=m.tri[(m.g==209)&(m.p[m.tri,2].min(1)<.21)&(m.p[m.tri,2].max(1)>-.105)]
 faces=h.tri[h.uv[h.tri,1].max(1)>.894]
 q=m.base[h.reps[ids]]
 normal=h.v[:,ids]+d+[.0,.027,.0]
 normal[:,:,2]=0.;normal=unit(normal)
 thickness=np.zeros(len(ids))
 testframes=np.unique(np.r_[np.arange(145.,214.01,2.25),np.arange(147.,211.,3.)])
 for iteration in range(12):
  involved=set();worst=[]
  disp=d+normal*thickness[None,:,None]
  for i in I(testframes):
   v=h.v[i].copy();v[ids]+=disp[i]
   hits=collision(v[faces],m.v[i,torso])
   if len(hits):
    bad=np.unique(faces[hits[:,0]])
    involved.update(map(int,bad));worst.append((time[i],len(hits)))
  if not involved:break
  if verbose:print(k,'pass',iteration,'pressure',len(involved),'peak',max(worst,key=lambda t:t[1]),flush=True)
  x=np.array(sorted(involved))
  d0=cKDTree(m.base[h.reps[x]]).query(q)[0]
  thickness+=.00086*np.exp(-.5*(d0/.0175)**2)
 assert not involved,('unresolved',len(involved))
 if thickness.max()>0:
  d+=normal*(thickness*1.07+.00028*ramp(thickness,.0,.00074))[None,:,None]
 if verbose:print(k,'max ease',round(thickness.max()*1e3,3),'changes',np.sum(thickness>.0003),flush=True)
 return h,ids,d
if __name__=='__main__':
 for k in pair:diagnostics(*fit(k))
