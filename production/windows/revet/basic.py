from bottom import *
z,bed,terrain,rocks,cover,edge,off=data()
domain,resample=circ()
old=np.load(S/'bank.npz')['bed'][adj]
w=np.zeros_like(z)
w[fine]=curve(X[fine],s['x'][0]+.31,s['x'][0]+2.56)*curve(Y[fine],s['y'][-1]-.21,s['y'][-1]-1.48)
def context(i):
 c=resample(read(i)[domain].astype('f'))
 h,u,v,_=np.moveaxis(c,2,0)
 h=curve(h,.0001,.004)*np.maximum(.0,h+off-z)
 q=np.ascontiguousarray([h,u,v],'f')
 if i>=-73:
  p=np.load(S/'store'/'parade'/('wet%+04d.npy'%i)).astype('f')[(slice(None),)+adj]
  p[0]=curve(p[0],.0001,.004)*np.maximum(0.,p[0]+old-z[fine])
  q[(slice(None),)+fine]+=w[fine]*(p-q[(slice(None),)+fine])
 return q
if __name__=='__main__':
 for i in (1,31,56,76,86,96,106,116,126,136,146,170,190):
  src=context(i)
  print(i,'h,z,u,v: -56 / -30 then -50 / -30',end=' ')
  for a,b in [(-56.,-30.),(-50.,-30.),(-58.,-32.)]:
   j=np.searchsorted(yy,b);u=np.searchsorted(xx,a)
   print(np.round([src[0,j,u],src[0,j,u]+z[j,u],*src[1:,j,u]],2),end=' ')
  print()
