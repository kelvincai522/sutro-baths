from hitbench import *
def distances(a=None,values=None,title='source',verbose=False):
 if a is None:a=Actor(626)
 m=a.m
 rows=[]
 for f in time[(time>=1020.)&(time<=1148.)]:
  v=m.world[I(f)] if values is None else values(a,f)
  info=[f]
  for hand in [9,16]:
   ids=np.flatnonzero(m.w[:,hand]>.04)
   tri=m.tri[np.isin(m.lb,[0,1,2,3,10,11,12,17,18,19])]
   candidates=v[tri]
   q=v[ids]
   okay=((candidates.max(1)>q.min(0)-.15)&(candidates.min(1)<q.max(0)+.15)).all(1)
   subset=candidates[okay]
   if len(subset):
    x,ix,y=near(q,subset);lowest=x.min()*1000.
    prop=m.lb[np.flatnonzero(np.isin(m.lb,[0,1,2,3,10,11,12,17,18,19]))[np.flatnonzero(okay)[y[x.argmin()]]]]
    n=contacts(v[m.tri[m.lb==hand]],subset)
   else:lowest=1000.;prop=-1;n=0
   info.extend([lowest,prop,n])
  rows.append(info)
 result=np.array(rows)
 print(title,'hands near',np.round(result[result[:,1].argmin()],2),np.round(result[result[:,4].argmin()],2))
 print('hits',result[:,[3,6]].max(0),np.sum(result[:,[3,6]],0))
 if verbose:
  for f in range(1020,1051,2):
   i=round((f-1020)*4)
   print(f,np.round(result[i,1:],1))
 return result
if __name__=='__main__':distances(verbose=True)
