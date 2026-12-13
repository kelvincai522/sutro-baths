from geometry import *
def pairs(v,m,filter_fn=None,extra=False):
 if filter_fn is None:
  tri=m.tri;labels=m.lb;mi=m.mi
 else:
  keep=filter_fn(m)
  tri=m.tri[keep];labels=m.lb[keep];mi=m.mi[keep]
 n,ix=selfhit(v,tri)
 slots=np.flatnonzero(ix>=0)
 other=ix[slots]
 lb=Counter(tuple(sorted([int(labels[i]),int(labels[j])])) for i,j in zip(slots,other))
 mt=Counter(tuple(sorted([int(mi[i]),int(mi[j])])) for i,j in zip(slots,other))
 if extra:return n,lb,mt,tri[slots],tri[other]
 return n,lb,mt
def tracker(a,fs=None,filter_fn=None,prop_names=('rails',),joint_ids=None,tag=''):
 m=a.m
 tri=m.tri
 if joint_ids is not None:
  tri=m.tri[np.isin(m.lb,joint_ids)]
 if fs is None:fs=np.arange(1020.,1050.1,.25)
 raw=Counter();new=Counter();selfcount=Counter();propc=defaultdict(list);dif=defaultdict(list)
 t=monotonic()
 for f in fs:
  old=m.world[I(f)].astype(float)
  v=a.positions(f)
  for p,q,note in [(old,raw,'source'),(v,new,'new')]:
   n,lb,mt=pairs(p,m,filter_fn)
   selfcount[note]+=n;q.update(lb)
   if note=='source':oldcount=lb
   else:
    for pair in set(oldcount)|set(lb):
     if lb[pair]!=oldcount[pair]:dif[pair].append((float(f),lb[pair]-oldcount[pair]))
  for k in prop_names:
   obj=prop(k).mesh
   for p,note in [(old,'source'),(v,'new')]:
    cnt=contacts(p[tri],obj)
    if cnt:propc[k,note].append((float(f),cnt))
 print(tag,'secs',round(monotonic()-t,2),'source',raw,'new',new,'total',selfcount)
 for k,val in dif.items():print('difference count',k,cluster(val))
 for key,val in propc.items():print('prop contacts',key,cluster(val))
if __name__=='__main__':
 from gesture import *
 a,h=candidates()
 tracker(a,filter_fn=lambda m:m.lb<17,prop_names=('rails',),joint_ids=[14,15,16],tag='guard')
