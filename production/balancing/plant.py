from geometry import *
def toes(h):
 t,y,z=h.q.T
 pieces=components(h,t>=155.)
 pieces=sorted([p for p in pieces if len(p)>10],key=lambda r:np.mean(y[r]))
 tips=[p[t[p]>t[p].max()-7.] for p in pieces]
 groups=np.zeros(len(t),'i')
 for k,p in enumerate(pieces):groups[p]=k+1
 h.toes=pieces;h.tips=tips;h.group=groups
 return h
def rows(h):
 t,y,z=h.q.T
 print(h.key,'low')
 for a,b in zip([-60,-40,-20,0,20,40,60,80,95,110,125,135,145,155,165,175,185],
                [-40,-20,0,20,40,60,80,95,110,125,135,145,155,165,175,185,200]):
  sel=(t>=a)&(t<b)&(z<0.)
  x=np.stack([*h.q[sel].T,h.weight[sel]],axis=1)
  print('% 4d'%a,'count',sel.sum(),'min',np.round(x.min(0)[:3],1),'max',np.round(x.max(0)[:3],1),'low',np.round(x[x[:,2].argmin(),:3],1))
 print(h.key,'toes')
 cuts=[150,150,137,135]
 for k,p in enumerate(h.toes):
  cut=(150,150,150,145,140)[k]
  ids=max(components(h,t>=cut),key=lambda ix:np.isin(ix,p).sum())
  print(k,len(ids))
  for a in np.arange(cut,200,7.):
   r=ids[(t[ids]>=a)&(t[ids]<a+7.)]
   if len(r)<2:continue
   print('%d'%a,len(r),'mean',np.round(h.q[r].mean(0),1),'min',np.round(h.q[r].min(0)[1:],1),'max',np.round(h.q[r].max(0)[1:],1),'w min',h.weight[r].min())
 print('q close',np.max(length(h.local-h.q)))
def heel(h,a,fs):
  v=h.world;t,y,z=h.q.T;ok=(h.weight>.82)&(z<-35.);heel=ok&(t<30.);ball=ok&(t>80.)&(t<145.);big=h.toes[0]
  cells=[heel,ball,*h.toes]
  for f in fs:
   i=I(f)
   m=a.W[i]@a.A[i,h.j]@h.axis
   angle=np.rad2deg(np.arcsin(-m[2,0]/a.scale[i,2]))
   gaps=np.array([v[i,c,2].min() for c in cells])
   ground=B.DECK[626][int(h.s<0)] if (h.j==19 or f<1035.) else B.BOARD
   pin=v[i,np.argmin(v[i,:,2])]
   local=h.q[np.argmin(v[i,:,2])]
   xyz=np.array([(v[i,c,:2][np.argmin(v[i,c,2])]-[35.621,77.85])*1.e3 for c in cells])
   print('%7.2f'%f,'pitch%6.2f'%angle,'gaps',np.round((gaps-ground)*1.e3,1),'anchor',np.round((pin[:2]-[35.621,77.85])*1.e3,1),'rel',np.round(local,1))
def report():
 m=mesh();a=Actor()
 for j in [12,19]:
  h=toes(part(m,j))
  if j==12:rows(h)
  heel(h,a,np.r_[np.arange(1027.,1035.,.5),np.arange(1040.,1048.,.5)] if j==12 else np.arange(1041.,1049.,.5))
if __name__=='__main__':report()
