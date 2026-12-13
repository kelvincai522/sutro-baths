"""Look along the line of sight northwest from the Cliff House towards the strait."""
import lobosept as L
from lobosept import np,Path,P
from station import camera,least_squares,orig,residual
def collect():
 L.west,L.east,L.south,L.north=542490.,542772.,4181330.,4182370.
 L.bbox=L.A.transform_bounds(L.west,L.south,L.east,L.north)
 pairs=L.walk('0-0-0-0')
 print('Tiles',len(pairs),'survey points',sum(p[1] for p in pairs),flush=True)
 pts=[]
 with L.ThreadPoolExecutor(4) as pool:
  for k,r in enumerate(pool.map(L.extract,pairs)):
   if len(r):pts.append(r)
 all0=np.concatenate(pts)
 print('Range',all0.shape,all0.min(axis=0),all0.max(axis=0),flush=True)
 np.save(P/'outer-strip.npy',all0)
 return all0
def dots(p):
 q=least_squares(residual,orig,max_nfev=150).x
 for b in range(-170,870,35):
  u=p[(p[:,1]>=b)&(p[:,1]<b+35)]
  if not len(u):continue
  v=u[(u[:,2]>2.7)&(u[:,0]<-66)]
  if len(v)==0:continue
  top=v[v[:,2].argmax(),:3]
  print(b,len(v),v[:,:3].min(axis=0).round(2),v[:,:3].max(axis=0).round(2), 'highest',top.round(1),'plate',camera(q,top[None,:]).round(1),flush=True)
if __name__=='__main__':
 p=collect() if not (P/'outer-strip.npy').exists() else np.load(P/'outer-strip.npy')
 dots(p)
