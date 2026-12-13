from pathlib import Path
import numpy as np,sys,zlib,json
import scipy.spatial as ss
import scipy.ndimage as nd
d=np.load('cypress/caps.npz')
mesh=np.load('cypress/solid.npz')['p']
source=Path('data')/(sys.argv[1]+'_dive')
info=json.loads((source/'domain.json').read_text());dx=info['dx'];nx,ny,_=info['shape'];z=info['sw']
for f in map(int,sys.argv[2:]):
 path=source/f'{f:04d}.v'
 if not path.is_file():continue
 a=np.frombuffer(zlib.decompress(path.read_bytes()),'u1').reshape((5,-1,ny,nx))
 k=a[0]>=254
 j=np.transpose(np.nonzero(k)); q=(j[:,::-1]+.5)*dx+[info['x0'],info['y0'],-z*dx]
 if not len(q):continue
 jj=(f-411)*4; world=q*[-1.,-1.,1.]+[15.25,42.716,.0]
 t=ss.cKDTree(d['joints'][jj]);dist,b=t.query(world)
 qcut=ss.cKDTree(mesh[jj]);neigh,_=qcut.query(world)
 ids,cnt=np.unique(b,return_counts=True)
 best=np.argsort(-cnt)[:4]
 print(f,len(q),q.mean(0).round(2),'to skin',np.round(np.quantile(neigh,[0,.5,.9,1]),4),'mm',list(zip(d['bones'][ids[best]].tolist(),cnt[best].tolist())))
