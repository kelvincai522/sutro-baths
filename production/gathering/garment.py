from cloth import *
@lru_cache(None)
def dress(k,top=218):
 m=mesh(k)
 ids=np.flatnonzero((m.group>=215)&(m.group<=top));raw=m.base[ids]
 tri,where=topology(m,ids)
 pairs=np.array(list(cKDTree(raw).query_pairs(1.e-6)),dtype='i').reshape((-1,2))
 if len(pairs):
  pieces,mapid=components(len(ids),pairs)
  first=np.array([x[0] for x in pieces])
 else:
  first=mapid=np.arange(len(ids))
 reps=ids[first];tri=mapid[tri]
 good=((tri[:,0]!=tri[:,1])&(tri[:,0]!=tri[:,2])&(tri[:,1]!=tri[:,2]))
 tri=tri[good];where=where[good]
 edge,cnt=edges(tri,True);G=graph(len(first),edge);boundary=edge[cnt==1]
 contour,lab=components(len(first),boundary)
 contour=sorted([q for q in contour if len(q)>1],key=lambda q:np.mean(m.p[reps[q],2]))
 uv=m.uv[reps];q=m.p[reps];v=m.v[:,reps].astype(float)
 return NS(k=k,m=m,ids=ids,raw=raw,tri=tri,where=where,pairs=pairs,mapid=mapid,first=first,reps=reps,
           edges=edge,counts=cnt,G=G,boundary=boundary,contour=contour,uv=uv,q=q,v=v,mi=m.mi[where],part=m.group[reps])
def describe(h):
 m=h.m
 print('skirt',h.k,len(h.ids),'welded',len(h.q),'tri',len(h.tri),'edges',len(h.edges),Counter(h.counts),'contours',[(len(x),np.round(h.q[x,2].mean(),3)) for x in h.contour])
 uv=m.uv[h.ids];z=uv[:,1];p=m.p[h.ids]
 print('uv',uv.min(0),uv.max(0),'z corr',np.corrcoef(z,p[:,2])[0,1])
 n,c=np.unique(np.round(z,4),return_counts=True);print('layers',len(n),[(round(float(r),4),int(v)) for r,v in zip(n,c) if v>=30][:25])
 for band in range(215,219):
  use=m.group[h.ids]==band
  print('band',band,'uv',np.round([z[use].min(),z[use].max()],4),'z',np.round([p[use,2].min(),p[use,2].max()],4))
 if len(h.pairs):
  a,b=h.ids[h.pairs.T]
  print('seams',len(a),'bind gap',length(m.p[a]-m.p[b]).max()*1000.,'posed',np.round(np.percentile(length(m.v[:,a]-m.v[:,b])*1e3,[50,95,99,100]),5))
 edge=length(h.q[h.edges[:,0]]-h.q[h.edges[:,1]])
 area,norm=facegeom(h.q,h.tri)
 print('edge mm',np.round(np.percentile(edge*1e3,[0,5,25,50,95,100]),2),'area mm²',np.round(np.percentile(area*1e6,[0,5,25,50,95,100]),2))
 print('merged raw hits',len(selfhit(h.q,h.tri)),'bind movement',np.round(length(m.bind[:,h.ids]-m.p[h.ids]).max(1)*1e3,3))
@lru_cache(None)
def colliders(k):
 m=mesh(k)
 lists={}
 tri=m.tri
 z=m.p[:,2]
 pant=np.isin(m.g,[209,211,212,214])&(z[tri].min(1)<.15)
 lists['legs']=tri[np.isin(m.g,[1,2])]
 lists['pants']=tri[pant]
 lists['hands']=tri[(m.g==0)&np.isin(m.lb,[8,9,15,16])]
 lists['waist']=tri[np.isin(m.g,[219,220])]
 return lists
def contacts(h,values=None,fs=np.arange(145.,214.01,1.),verbose=False):
 m=h.m;coll=colliders(h.k)
 if values is None:values=h.v
 groups={k:[] for k in ['self',*coll.keys()]}
 for f in fs:
  i=I(f);v=values[i];vt=v[h.tri]
  selfp=selfhit(v,h.tri)
  hits={'self':selfp[:,0]}
  for k,tri in coll.items():
   vv=m.v[i,tri];over=((vv.max(1)>v.min(0))&(vv.min(1)<v.max(0))).all(1)
   out=collision(vt,vv[over])
   if k=='waist':
    keep=np.max(h.q[h.tri[out[:,0]],2],1)<.07
    out=out[keep]
   hits[k]=out[:,0]
  for k,ix in hits.items():
   if len(ix):groups[k].append([float(f),len(ix)])
  if verbose and f%4==0:
   print('frame',f,' '.join('%s %d'%(k,len(ids)) for k,ids in hits.items()))
 for k,counts in groups.items():print('contacts',k,cluster(counts,fs[1]-fs[0])[:8])
 return groups
def quick():
 for k in pair:
  h=dress(k);describe(h);contacts(h)
if __name__=='__main__':quick()
