from basin import *
a=np.load(S/'bank.npz')
z,bump,cover,bound,edge=(a[k] for k in ('bed','bump','cover','bound','edge'))
for tag in sys.argv[1:]:
 print('case',tag)
 j=np.searchsorted(yy,[-51,-48,-45,-43,-41,-39,-37,-35,-33])
 for f in range(0,177,8):
  f0=1 if not f else f
  path=S/'store'/tag/('wet%+04d.npy'%f0)
  if not path.is_file():continue
  h,u,v=np.load(path).astype('f')
  valid=((h>.0125)|(bump>.091)).astype('uint8')
  valid=cv2.morphologyEx(valid,cv2.MORPH_CLOSE,np.ones((5,7),'uint8'))
  n,l,stats,centers=cv2.connectedComponentsWithStats(valid)
  lab=l[182,91]
  region=(l==lab)&(h>.0125)&(X< -23)
  lead=np.max(np.where(region,X,-55.),axis=1)
  extent=np.array([np.median(lead[k-3:k+4]) for k in j])
  wake=np.mean(u[(Y>-42.)&(Y<-36)&(X>-39.)&(X<-35.)&(h>.008)]) if np.any((Y>-42.)&(Y<-36)&(X>-39.)&(X<-35.)&(h>.008)) else 0.
  print('%3d'%f0,' '.join('%4.1f'%-x for x in extent),'%5.2f'%wake,'%4.1f'%(region.sum()*dx*dx))
