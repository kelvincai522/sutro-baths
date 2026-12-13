from pathlib import Path
import numpy as np
import shallows as s
z=np.load('inlet/quiet.npz')
v=z['v'];l=z['lookup'];b=z['bank']
nx=int(np.flatnonzero(v[:,1]!=v[0,1])[0]);ny=int(np.flatnonzero(v[::nx,0]!=v[0,0])[0])
n=nx*ny;x,y=v[:nx,0].astype(float),v[:n:nx,1].astype(float)
for first in ('b','a'):
 print(first)
 poses={int(a[1:]):z[a] for a in z.files if a.startswith(first) and a[1:].isdigit()}
 counts=np.zeros(len(v),'i')
 ids={}
 score={}
 for group,window in s.WINDOWS:
  for num in group:
   if num not in (288,293,294,292,287,295,297,291):continue
   p=s.Patch(num,window,poses,x,y)
   rows=set()
   nrec=0
   for ix,tick,vals in p.run():
    rows.update(ix)
    idx=l[ix];ii=b[idx]
    if (idx>0).any():assert (ii[:,0]>=0).all()
    txt=b.ravel()[ii[:,0].astype('i')+tick]
    valid=(idx>0)&(tick>=ii[:,1])&(tick<=ii[:,2])
    score[num]=score.get(num,0)+np.sum(valid&(s.encode(vals)==txt))
    nrec+=len(idx)
   ids[num]=rows;counts[list(rows)]+=1
   print(num,len(rows),nrec,score[num],(l[list(rows)]==0).sum(),flush=True)
 for k in (288,293,294):
  print(k,[(a,len(ids[k]&c)) for a,c in ids.items() if a!=k])
print('check',len(l),len(b))
L=b[l[l>0]]
print('Free',b.size-int(np.sum(3+L[:,2]-L[:,1]+1))-3)
print('leading and trailing zero', np.sum(b.ravel()[(abs(L[:,0])+L[:,1]).astype('i')]==8388608),np.sum(b.ravel()[(abs(L[:,0])+L[:,2]).astype('i')]==8388608))
