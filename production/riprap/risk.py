from rocks import *
ts=(29,72,121,159,174,194)
counts=np.load('riprap/visible.npy')
most=np.max(counts,axis=0)
def assess():
 scores={}
 select=np.flatnonzero(most>=2400)
 for j in select:
  for k in select:
   if j<=k or family(j)!=family(k):continue
   for t,f in enumerate(ts):
    impact=min(counts[t,j],counts[t,k])
    if impact<2400:continue
    pt=camera(P[[j,k]],f)[:,:2]
    d=np.linalg.norm(pt[0]-pt[1])
    if d>1350.:continue
    v=np.array([R[n].T@(a['C'+str(f)]-P[n])/S[n] for n in [j,k]])
    v/=np.linalg.norm(v,axis=1)[:,None]
    diff=np.arccos(np.clip(v[0]@v[1],-1.,1.))*180/np.pi
    sim=1. if I[j]==I[k] else .76
    if diff>81.:continue
    score=impact**.88*sim/(d+184.)*(.38+.62*(1.-diff/81.))
    if score>scores.get((j,k),(0.,))[0]:
     scores[j,k]=(score,f,round(diff),round(d),int(impact))
 return sorted([(v[0],j,k,*v[1:]) for (j,k),v in scores.items()],reverse=True)
if __name__=='__main__':
 ranks=assess()
 print(len(ranks),'pairs')
 for m,j,k,f,d,r,s in ranks[:16]:
  print(round(m,2),j,I[j],k,I[k],f,d,r,s,int(most[j]),int(most[k]))
