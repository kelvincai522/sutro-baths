"""Match the very low-frequency light falloff between eyes on faded cards.

The full reproductions are left unmodified. These adjustments are applied only
to paired detail views. No image content migrates between the two eyes.
"""
from register import *
def luma(x):return cv2.cvtColor(x,cv2.COLOR_RGB2GRAY)
def summarize(a,b):
 def small(x):return np.float32(cv2.resize(luma(x),(7,7),interpolation=cv2.INTER_AREA))
 return np.round(small(a)-small(b),0)
def fix(a,b,amount=.92):
 # Lens falloff at the edges differs between scans. Fit a gentle surface for
 # flat-fielding with confidence from local contrast and residual matching.
 g=np.float64([cv2.resize(luma(x),(80,80),interpolation=cv2.INTER_AREA) for x in [a,b]])
 m=np.mean(g,axis=0);dist=g[0]-g[1]
 gx=cv2.Sobel(m,-1,1,0,ksize=3,scale=1./8)
 gy=cv2.Sobel(m,-1,0,1,ksize=3,scale=1./8)
 w=1./np.sqrt(1.+(gx*gx+gy*gy)/165.)
 y,x=np.mgrid[-1:1:80j,-1:1:80j]
 def basis(x,y):return np.stack([np.ones_like(x),x,y,x*y,x*x,y*y,x*x*y,x*y*y,x*x*x,y*y*y],axis=-1)
 design=basis(x,y).reshape(-1,10)
 err=dist.reshape(-1)
 wt=w.ravel()
 for j in range(7):
  c=np.linalg.lstsq(design*wt[:,None],err*wt,rcond=None)[0]
  err2=err-design@c; dev=max(2.2,1.4826*np.median(abs(err2)))
  wt=w.ravel()/np.sqrt(1.+(err2/(2.4*dev))**2)
 field=cv2.resize(np.float32(design@c).reshape(80,80),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)
 field=np.clip(field,-69.,69.)[:,:,None]*(.5*amount)
 def balance(img,sign):return (img.astype(np.float32)+sign*field+.5).clip(0,255).astype('uint8')
 return balance(a,-1),balance(b,1)
if __name__=='__main__':
 from mount import obs
 for sol in json.loads((WORK/'solutions.json').read_text()):
  a,b=obs(sol);e=summarize(a,b);x,y=fix(a,b);g=summarize(x,y)
  print(sol['n'],'before',np.round([e.min(),e.max(),e.mean(),e.std()],1),'after',np.round([g.min(),g.max(),g.mean(),g.std()],1),flush=True)
