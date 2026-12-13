"""Orthographic continuity and perspective shutter test of the spray trajectories."""
from jet import *
from projection import project,path
import cv2,sys
cv2.setNumThreads(1)
cam=path()
def oldsrc():
 seed=130062+787
 s=np.load(SRC/'spray.npy')
 rng=np.random.default_rng(seed)
 r=.00159*(s[:,6]/.00223)**.745*rng.uniform(.741,1.226,len(s))
 style=np.random.default_rng(seed+141091)
 er=style.uniform(.263,.714,len(s))
 th=np.arctan2(s[:,1],s[:,0]+.09)
 th+=.29*np.sin(7.*th+3.4*s[:,2])+style.normal(0.,.424,len(s))
 shift=np.c_[np.cos(th),np.sin(th)]
 push=ease(s[:,5],.38,2.7)*ease(s[:,2],.635,.086)*style.uniform(.09,1.38,len(s))
 s[:,3:5]+=shift*push[:,None]
 return np.c_[s,r,er]
def old(s,f):
 p=s[:,:3];u=s[:,3:6];r=s[:,-2];d=s[:,8];t=s[:,7]
 age=(f-1.)/HZ-t
 ids=np.flatnonzero((age>=-.004)&(age<1.27))
 z,v=move(p[ids],u[ids],d[ids],age[ids])
 a=ids[(z[:,2]>-.041)&(z[:,2]<2.691)]
 z,v=move(p[a],u[a],d[a],age[a])
 dist=np.linalg.norm(z[:,:2]-p[a,:2],axis=1)
 fall=ease(-v[:,2],.467,1.956)*ease(age[a],.148,.351)
 radius=r[a]*(1-s[a,-1]*fall*(.21+.79*ease(dist,.178,.632)))
 return np.c_[z,v,radius]
def screen(f,p,dt):
 surf=np.array([15.25,42.716,0.])
 yaw=np.array([-1.,-1.,1.])
 pos=(p[:,:3]+p[:,3:6]*dt/24.)*yaw+surf
 c=cam[f-1]+(cam[f]-cam[f-2])*dt*.5
 return project(pos,c)
def draw(f,rows,chunk=572,h=416,kind=0,scale=.528):
 z0=np.array([15.458,42.816,0.])
 ref=project(z0,cam[f-1])
 W,H=chunk,h
 if kind:ref=np.zeros(3)
 img=np.zeros((H,W),np.float32)
 # Integrate a gaussian footprint over a short shutter.
 t=.164
 for dt in np.linspace(-t,t,17):
  d=screen(f,rows,dt)
  if kind:
   k=375.
   a=(rows[:,:3]+rows[:,3:6]*dt/24.)
   xy=np.c_[-a[:,0]-.19,-a[:,2]]*k+np.array([W*.5,H*.91])
   area=(rows[:,6]*k)**2
  else:
   xy=(d[:,:2]-ref[:2])*scale+np.array([W*.5,H*.91])
   area=(rows[:,6]/d[:,2]*cam[f-1,6]*3840/36*scale)**2
  pt=np.floor(xy).astype(int)
  for i,j in ((0,0),(1,0),(0,1),(1,1)):
   q=pt+[i,j]
   ok=np.all((q>=0)&(q<[W,H]),axis=-1)&(d[:,2]>.1)
   w=np.prod(1-abs(q[ok]-xy[ok]),axis=1)
   np.add.at(img,(q[ok,1],q[ok,0]),area[ok]*w)
 img=cv2.GaussianBlur(img,(9,9),1.06)
 out=(22+226*(1.-np.exp(-.102*img))**.67).astype(np.uint8)
 cv2.putText(out,str(f),(10,20),cv2.FONT_HERSHEY_SIMPLEX,.67,255,1,cv2.LINE_AA)
 return out
if __name__=='__main__':
 rng=np.random.default_rng(72398219);b=source(rng);src=launches(b,rng);prior=oldsrc()
 fs=[int(x) for x in sys.argv[1:]] or [424,430,434,439]
 rows=[]
 for f in fs:
  a=draw(f,old(prior,f));c=draw(f,sample(src,f))
  rows.append(np.hstack((a,c)))
 cv2.imwrite(str(DIR/'sheet.jpg'),np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,98])
