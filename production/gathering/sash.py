from preview import *
def bands(k):
 h=copy.copy(dress(k,220));h.m=revised(k);h.v=h.m.v[:,h.reps].astype(float)
 return h
def study(k):
 h=bands(k);m=h.m
 print('all',k,len(h.ids),len(h.q),len(h.pairs),'contours',[(len(x),np.round(h.q[x,2].mean(),4)) for x in h.contour[:8]])
 print('duplicates',Counter(tuple(x) for x in m.group[h.ids[h.pairs]]))
 for g in range(218,221):
  ids=m.parts[g];xyz=m.p[ids];uv=m.uv[ids];v=m.v[:,ids]
  print('group',g,'uv',np.round([uv.min(0),uv.max(0)],5))
  print('palette',np.round(np.percentile(length(xyz[:,:2]+[0,.027])*1e3,[0,25,50,75,100]),1))
  z,c=np.unique(np.round(uv[:,1],4),return_counts=True);print('v',[(round(float(r),4),int(s)) for r,s in zip(z,c) if s>10][-8:])
 for a,b in [(218,219),(219,220)]:
  ids=m.parts[a];ix=m.parts[b]
  d,j=cKDTree(m.base[ids]).query(m.base[ix])
  low=d<1e-5
  y=ids[j[low]];x=ix[low]
  if not len(x):continue
  gaps=length(m.v[:,y]-m.v[:,x])*1e3
  print(a,b,'seam',len(x),'gap mm',np.round(np.percentile(gaps,[0,10,50,95,100]),3),'bind',round(length(m.p[y]-m.p[x]).max()*1e3,3))
 top=h.contour[-1];ix=h.reps[top];tri=colliders(k)['pants']
 for f in [150.,170.,188.]:
  i=I(f);v=m.v[i].astype(float);q=v[ix]
  d,c,j=near(q,v[tri]);t=np.arctan2(q[:,0],-q[:,1]-.027)
  groups=np.floor((t/np.pi+1.)*6.).astype(int)
  row=[np.rint(np.mean(d[groups==b])*1e3).astype(int) if (groups==b).any() else -1 for b in range(12)]
  print('F',f,'top clearance',np.round(np.percentile(d*1e3,[0,5,50,95,100]),1),np.array(row))
  print('open z',np.round(np.array([q[:,2].min(),q[:,2].max()]),3),'hits top',len(collision(v[m.tri[np.isin(m.g,[219,220])]],v[tri])))
if __name__=='__main__':
 for k in pair:study(k)
