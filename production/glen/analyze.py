from ledges import *
from PIL import Image
from scipy.ndimage import gaussian_filter
import json
def select(f):
 idx=np.load(d/('seen'+str(f)+'.npz'))['idx']
 idx=idx[360:1080,:1850]
 colors=np.random.default_rng(4).uniform(.35,1,(40002,1))*np.array([[255.,154.,46.]])
 colors[3500]=[120,120,139]
 colors[10000:20000]=colors[10000:20000,:1]*[.38,.62,1.]
 colors[30000:40000]=colors[30000:40000,:1]*[.6,1.,.65]
 colors[-1]=[32.,47.,60.]
 Image.fromarray(colors[idx].astype('uint8')).save(d/('m'+str(f)+'.png'))
 extent0=idx[168:361,421:1391]
 n=make_normals(X,Q)
 tree=cKDTree(X)
 ids,cts=np.unique(extent0,return_counts=True)
 chosen=np.argsort(-cts)
 for j in chosen[:22]:
  ref=ids[j]
  if ref<10000:continue
  o=fields[ref//10000-1];k=ref%10000;w=o.p[k]
  distance,index=tree.query(w)
  print(ref,int(cts[j]),w.round(1),round(o.span[k],2),int(o.i[k]),n[index].round(1),round(distance,2))
if __name__=='__main__':select(279)
