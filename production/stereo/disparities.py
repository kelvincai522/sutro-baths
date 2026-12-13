from register import *
for s in json.loads((WORK/'solutions.json').read_text()):
 n=s['n']
 xy,uv,size=measurements(n)
 d1,d2,dt=s['linear']
 a,b=((uv-size*.5)/size[0]).T
 m,p,t,r,u,v=s['vert']
 dy=xy[:,1]-uv[:,1]-(m*a+p*b+t+r*a*a+u*a*b+v*b*b)
 dx=xy[:,0]-uv[:,0]-(d2*a-d1*b)-s['center']
 good=np.abs(dy)<2
 g,h=8,5
 x=(xy[:,0]/size[0]*g).astype(int)
 y=(xy[:,1]/size[1]*h).astype(int)
 print(n,np.round(np.percentile(dx[good],[1,99]),1),'near +')
 for j in range(h):
  def f(i):
   m=(x==i)&(y==j)&good
   return '%4d'%round(np.median(dx[m])) if m.sum()>3 else '   .'
  print(' '.join(f(i) for i in range(g)))
