"""Offline dual quaternion estimates for fast trajectory and garment studies."""
import sys
sys.dont_write_bytecode=True
from action import *
from action import _rotation,_unit,_norm,_dot,_mv,_q,_transpose
from numba import njit
from stage import board
@njit(cache=True)
def skin(w,ix,qr,dual,v):
 n=len(v);out=np.empty((n,3))
 for i in range(n):
  h,x,y,z=qr[ix[i]]
  a=b=c=d=e=f=g=q=0.
  for j in range(w.shape[1]):
   wg=w[i,j]
   if wg==0.:continue
   jh,jx,jy,jz=qr[j]
   if h*jh+x*jx+y*jy+z*jz<0.:wg=-wg
   a+=wg*jh;b+=wg*jx;c+=wg*jy;d+=wg*jz
   th,tx,ty,tz=dual[j]
   e+=wg*th;f+=wg*tx;g+=wg*ty;q+=wg*tz
  m=2./(a*a+b*b+c*c+d*d)
  x,y,z=v[i]
  px,py,pz=c*z-d*y,d*x-b*z,b*y-c*x
  out[i,0]=x+m*(a*px+c*pz-d*py+a*f-b*e+c*q-d*g)
  out[i,1]=y+m*(a*py+d*px-b*pz+a*g-c*e+d*f-b*q)
  out[i,2]=z+m*(a*pz+b*py-c*px+a*q-d*e+b*g-c*f)
 return out

def generate(p,patch=None,pre=True):
 a=Study('base',p.k);f=p.f
 s,r=p.pose()
 x,rw=p.world()
 q=_q(r)
 tx=s-_mv(r,p.sk[:,0])
 d=np.concatenate((-_dot(tx,q[:,:,1:])[:,:,None],tx*q[:,:,:1]+np.cross(tx,q[:,:,1:])),axis=-1)*.5
 vert=np.empty((len(f),len(a.v),3),'f')
 ids=a.w.argmax(1)
 assert np.all(a.w.sum(1)>.99)
 if pre and hasattr(a,'pre'):base=a.pre
 else:base=np.broadcast_to(a.v,a.posed.shape)
 rows=np.maximum(0,np.minimum(np.round((f-144.)).astype(int),len(base)-1))
 for i in range(len(f)):
  b=base[rows[i]].astype(float)
  if patch is not None:patch(b,i)
  vert[i]=skin(a.w,ids,q[i],d[i],b)@p.root[i].T+p.loc[i]
 a.time=f;a.dt=np.median(np.diff(f));a.projection=a.projection[rows];a.eye=a.eye[rows]
 a.posed=vert;a.skel=s;a.wskel=x
 a.D=np.tile(np.eye(4),(len(f),25,1,1))
 a.D[:,:,:3,:3]=rw;a.D[:,:,:3,3]=x-_mv(rw,p.sk[:,0])
 return a

def montage(a,times,name='figure',cols=4,**kw):
 board([a.pane(f,**kw) for f in times],name,cols)
def assess():
 for k in (485,601):
  p=Player(k,np.arange(145.,215.,1.))
  a=generate(p)
  b=Study('base',k)
  print(k,'skin difference in mm')
  for f in (145,150,165,185,200,214):
   delta=_norm(a.obj(f)[0]-b.obj(f)[0])*1.e3
   print(f,np.percentile(delta,[5,50,90,95,99,100]).round(4))
if __name__=='__main__':assess()

def armature(p):
 from motion import plank
 if p.k==601:plank(p)
 else:
  from motion import steps
  steps(p)

def correction(k,f):
 archive=[]
 for j in (9,16):
  a=np.load(out/f'pose{k}_{j}.npz')
  s,v,x=a['f'],a['ids'],a['patch']
  t=(f-s[0])/(s[1]-s[0])
  i=np.clip(np.floor(t).astype(int),0,len(s)-2)
  u=np.clip(t-i,0.,1.)
  q=x[i]+(x[i+1]-x[i])*u[:,None,None]
  archive.append((v,q))
 def patch(b,i):
  for ids,field in archive:b[ids]+=field[i]
 return patch
def guide(k,f):
 p=Player(k,f)
 armature(p)
 a=generate(p,correction(k,f))
 return p,a
