"""Give neighbouring blocks distinct scanned faces and match their old stone seats."""
from risk import *
from scipy.optimize import least_squares
from itertools import permutations,product
orient=[]
for idx in permutations([0,1,2]):
 for sign in product([-1,1],repeat=3):
  m=np.eye(3)[list(idx)]*np.array(sign)
  if np.linalg.det(m)>.5:orient.append(m)
orient=np.array(orient)
rng=np.random.default_rng(18991218)
axis=rng.normal(size=(48,3));axis/=np.linalg.norm(axis,axis=-1)[:,None]
axis=np.vstack((axis,np.eye(3),-np.eye(3)))
state=dict()
for k,v in enumerate(V):
 h=ConvexHull(v);w=v[h.vertices]
 mid=(w.max(0)+w.min(0))*.5
 state[k]=(w,mid,np.ptp(w,axis=0))
def match(target,ref,weights):
 j=I[target];A=R[target];d=P[target];L=S[target]
 w,c,span=state[j]
 old=w*L@A.T
 unit=np.linalg.norm(span*L)
 centre=c*L@A.T
 hint=old@axis.T
 lo,hi=hint.min(0),hint.max(0)
 best=None
 for k in ref:
  t,b,size=state[k]
  fit=np.einsum('ijk,k->ij',np.abs(orient.transpose((0,2,1))),span*L)/size[None,:]
  candidates=(t-b)[None,:,:]*fit[:,None,:]
  ro=A@orient
  co=candidates@ro.transpose((0,2,1))+centre
  scaled=co@axis.T
  margin=scaled.max(1)-hi
  error=(scaled.min(1)-lo)**2+margin**2
  overlap=np.maximum(0.,margin[:,-4])**2+.5*margin[:,-4]**2
  aspect=(fit.max(1)/fit.min(1))
  cost=error.mean(1)+overlap*.19+np.maximum(.0,aspect-1.87)**2*unit**2*.004
  cost*=weights[k]
  i=cost.argmin()
  if best is None or cost[i]<best[0]:best=(cost[i],k,ro[i],fit[i])
 err,k,R0,L0=best
 t,b,size=state[k]
 oldnorm=np.sqrt(np.mean(np.sum((old-centre)**2,axis=1)))
 def calc(x):
  M=Rotation.from_rotvec(x[:3]).as_matrix()@R0
  vec=L0*np.exp(x[3:6])
  cen=centre+x[6:9]*unit
  return M,vec,cen
 def opt(x):
  M,vec,cen=calc(x)
  pts=(t-b)*vec@M.T+cen
  delta=pts@axis.T
  bottom=delta.min(0)-lo;top=delta.max(0)-hi
  return np.r_[bottom/unit,top/unit,top[-4]*6.4/unit,bottom[-4]*3.5/unit, np.maximum(0.,top)*.39/unit,np.minimum(0.,bottom)*.39/unit,x*np.array([.092]*3+[.28]*3+[1.6]*3)]
 optima=least_squares(opt,np.zeros(9),max_nfev=27,bounds=(-np.r_[[.49]*3,[.197]*3,[.059]*3],np.r_[[.49]*3,[.197]*3,[.059]*3]))
 rot,scale,z=calc(optima.x)
 pos=z+d-b*scale@rot.T
 prev=W=old+d
 trial=t*scale@rot.T+pos
 delta=np.ptp(trial,axis=0)/np.ptp(prev,axis=0)
 return k,pos,rot,scale,np.std(optima.fun),abs(np.max(trial[:,2])-np.max(prev[:,2])),delta
if __name__=='__main__':
 ranks=assess()
 changes=[];skip=set()
 for score,j,k,*_ in ranks:
  if score<1.83:break
  if j in skip or k in skip:continue
  g=k if most[k]<=most[j] else j
  if g>=13883:continue
  v=shape(g)
  if v[:,1].max()>-16.27 or v[:,0].min()<-60.:continue
  changes.append(g);skip.add(g)
 print('Changing',len(changes),'of',len(I),'stones',flush=True)
 assert changes[0]==9681
 groups={labels(n) for n in range(56)}
 done=[];oldI=I.copy()
 for g in changes:
  related=np.argsort(np.linalg.norm((P-P[g])*[1.,1.,.64],axis=1))
  pick=[]
  for grp in sorted(groups):
   if grp==family(g):continue
   members=[n for n in range(56) if labels(n)==grp]
   near=next((np.linalg.norm(P[z]-P[g]) for z in related if most[z]>2100 and family(z)==grp),32.)
   choose=rng.choice(members)
   pick.append((near+rng.uniform(.0,.21),int(choose)))
  ref=[z for _,z in sorted(pick,reverse=True)[:6]]
  weights={e:1.+.72*max(0.,12./max(.8,dd)-1.) for dd,e in pick}
  new,pos,rot,scale,quality,top,dims=match(g,ref,weights)
  if g!=9681 and (np.any(np.abs(pos-P[g])>.44) or np.max(scale)>50.):continue
  def out_of_frame(v):
   return not np.any((v[:,0]>-180)&(v[:,0]<4020)&(v[:,1]>-180)&(v[:,1]<2340)&(v[:,2]>0.))
  if any(not out_of_frame(camera(points,f)) for points in (shape(g),V[new]*scale@rot.T+pos) for f in (238,244,259,279,288)):
   print('Out of bounds',g);continue
  assert labels(new)!=family(g)
  if (quality>.046 or top>.108 or min(dims)<.83 or max(dims)>1.19) and g!=9681:
   print('Kept',g,round(quality,3),round(top,3),dims.round(3),flush=True)
   continue
  print('Fitted',g,int(I[g]),'->',new,'distance',round(quality,4),'top',round(top,4),'size',dims.round(3),flush=True)
  I[g]=new;P[g]=pos;R[g]=rot;S[g]=scale
  done.append(g)
 J=np.int32(done)
 eul=Rotation.from_matrix(R[J]).as_euler('xyz')
 for f in [238,244,259,279,288]:
  for j in done:
   v=camera(shape(j),f)
   assert not np.any((v[:,0]>-128)&(v[:,0]<3968)&(v[:,1]>-128)&(v[:,1]<2288)&(v[:,2]>0.)),(j,f)
 np.savez_compressed('riprap/replace.npz',idx=J,current=oldI[J],new=I[J],loc=np.float32(P[J]),scale=np.float32(S[J]),rot=np.float32(eul))
 print('Saved',len(done),'exchanges including',done[0],labels(oldI[9681]),'to',family(9681))
 print('Worst remaining risks',assess()[:2])
