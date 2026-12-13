from pathlib import Path
import sys,os
sys.dont_write_bytecode=True
out=Path(__file__).resolve().parent;root=out.parent
sys.path[:0]=[str(out),str(root)]
os.environ.update(NUMBA_CACHE_DIR=str(out/'cache'),NUMBA_NUM_THREADS='1')
import numpy as np
from PIL import Image,ImageDraw
from numba import njit
from scipy.spatial.transform import Rotation
from perch import _x,_y,_z,_unit,_norm,_dot,_mv,_arc,_pulse,_ramp
KEYS={485:'bm01',601:'bf10',486:'bf01',487:'bf08'}

@njit(cache=True)
def raster(V,F,M,rgb,zbuf):
 h,w=zbuf.shape
 for i in range(F.shape[0]):
  a,b,c=F[i]
  x,y,z,L=V[a]
  u,v,w1,Lb=V[b];h1,j,k,Lc=V[c]
  x0=max(0,int(np.floor(min(x,u,h1))))
  y0=max(0,int(np.floor(min(y,v,j))))
  x1=min(w,int(np.ceil(max(x,u,h1))+1))
  y1=min(h,int(np.ceil(max(y,v,j))+1))
  if x0>=x1 or y0>=y1:continue
  u-=x;h1-=x;v-=y;j-=y;k-=z;w1-=z
  d=u*j-h1*v
  if abs(d)<1e-14:continue
  for yi in range(y0,y1):
   for xi in range(x0,x1):
    wa=((xi-x)*j-(yi-y)*h1)/d
    wb=((yi-y)*u-(xi-x)*v)/d
    if wa<0 or wb<0 or wa+wb>1:continue
    depth=z+w1*wa+k*wb
    if depth<zbuf[yi,xi]:continue
    zbuf[yi,xi]=depth
    light=L+(Lb-L)*wa+(Lc-L)*wb
    for q in range(3):rgb[yi,xi,q]=min(255,int(light*M[i,q]))

def palette(k):
 base=[[214,154,112],[246,239,227],[98,37,32],[224,212,180],[50,41,22],[54,40,27]]
 if k==485:return np.array(base+[[46,58,78],[46,58,78],[239,228,209]])
 if k==601:
  base[5]=[43,32,22]
  return np.array(base+[[48,62,76],[38,39,48],[43,57,72],[48,62,79],[40,36,34]])
 c=[46,57,77] if k==487 else [105,42,37]
 return np.array([[219,227,235] if k==487 else [181,61,35]]+base+[c,[241,232,203],c,c,c,c])
def proj(v,m):
 p=v@m[:,:3].T+m[:,3]
 p=p[...,:3]/p[...,3,None]
 p[...,:2]=p[...,:2]*[1920.,-1080.]+[1920.,1080.]
 p[...,2]*=-1.
 return p
def paint(items,ctr,w,h,span,axis=None,cam=None,ss=2):
 width=w*ss;height=h*ss
 canvas=np.full((height,width,3),[179,183,170],np.uint8)
 depth=np.full((height,width),-1.e5,'f')
 if cam is not None:
  matrix,eye=cam
  center=proj(ctr,matrix)
  axis=_unit(eye-ctr)
 else:
  axis=_unit(np.array(axis,dtype=float))
  right=_unit(np.cross([0.,0.,1.],axis))
  up=np.cross(axis,right)
  M=np.column_stack((right,-up,axis))
 sun=_unit(np.array([-.53,-.68,1.03]))
 fill=_unit(np.array([.74,-.24,.16]))
 for v,t,col in items:
  if cam is not None:
   q=proj(v,matrix)-center
   q[:,:2]*=width/span
  else:q=(v-ctr)@M*width/span
  q[:,:2]+=[width/2,height/2]
  a,b,c=t.T
  n=np.cross(v[b]-v[a],v[c]-v[a])
  normal=_unit(np.stack([np.bincount(t.ravel(),np.repeat(x,3),minlength=len(v)) for x in n.T],1))
  L=.37+.69*np.clip(normal@sun,0.,1.)+.27*np.clip(normal@fill,0.,1.)+.07*np.clip(normal[:,2],0.,1.)
  L+=.21*np.clip(1.-normal@axis,0.,1.)**3*np.clip(normal[:,2]+.23,0.,1.)
  raster(np.ascontiguousarray(np.column_stack((q,L)),'f'),np.ascontiguousarray(t,'i'),np.ascontiguousarray(col,'f'),canvas,depth)
 im=Image.fromarray(canvas)
 return im if ss==1 else im.resize((w,h),Image.Resampling.LANCZOS)
def text(im,title):
 ImageDraw.Draw(im).text((6,6),title,fill=(247,248,226),stroke_width=1,stroke_fill=(32,28,25))
 return im
def board(images,name,cols=3):
 w,h=images[0].size
 img=Image.new('RGB',(cols*w,((len(images)+cols-1)//cols)*h))
 for i,item in enumerate(images):img.paste(item,((i%cols)*w,(i//cols)*h))
 img.save(out/(name+'.jpg'),quality=96)
class Study:
 def __init__(self,tag,k):
  self.k=k
  self.tag=tag
  archive=np.load(out/(tag+'.npz'))
  source=str(k)
  for key in archive.files:
   if key.startswith(source):setattr(self,key[len(source):],archive[key])
   if key in ('time','eye','projection'):setattr(self,key,archive[key])
  self.col=palette(k)[self.m]
  self.world=self.root[:,None,:,:]@self.bone
  self.D=self.world@np.linalg.inv(self.rest)
  self.basis=self.bone@np.linalg.inv(self.rest)
  self.skel=self.bone[:,:,:3,3]
  self.wskel=self.world[:,:,:3,3]
  self.bind=np.load(root/'geometry'/'people'/(KEYS[k]+'.npz'))
  self.ground=np.load(out/'ground.npz')
  self.dt=np.median(np.diff(self.time))
 def index(self,f):
  i=int(np.searchsorted(self.time,f-1.e-6))
  assert abs(f-self.time[i])<1.e-5
  return i
 def cam(self,f):
  i=self.index(f)
  return self.projection[i],self.eye[i]
 def obj(self,f):
  return self.posed[self.index(f)].astype(float),self.t,self.col
 def fixed(self,key):
  stem=key+str(self.k)
  q=self.ground[stem+'v'];t=self.ground[stem+'t']
  return q,t,np.tile([176,195,182] if key=='rail' else [138,86,60],(len(t),1))
 def pane(self,f,mode='body',axis=None,w=362,h=294,span=None,ss=2,props=True,full=False):
  i=self.index(f)
  if mode=='body':
   center=self.wskel[i,3]+[.179 if self.k==485 else 0.,0.,-.083]
  if mode=='figure':center=self.wskel[i,0]+[0.,0.,-.02]
  if mode=='head':center=.5*(self.wskel[i,5]+self.wskel[i,23])
  if mode in ('left','right'):
   j=9 if mode=='left' else 16
   center=self.posed[i,self.w[:,j]>.83].mean(0)
  if mode=='sleeve':center=.5*(self.wskel[i,7]+self.wskel[i,9])
  if span is None:
   span=(.32 if mode in ('left','right') else 1.45) if axis is not None else (340 if self.k==485 else 231)
  items=[self.obj(f)]
  if props:items.extend([self.fixed(s) for s in ('rail','deck')])
  cam=self.cam(f) if axis is None else None
  return text(paint(items,center,w,h,span,axis=axis,cam=cam,ss=ss),str(f))
def series(tag,k,times,label,cols=4,**kwargs):
 variants=[Study(n,k) for n in ([tag] if type(tag)==str else tag)]
 ims=[a.pane(f,**kwargs) for f in times for a in variants]
 board(ims,label,cols)
if __name__=='__main__':
 series('base',485,(145,148,153,158,162,167,171,176),'steps',mode='body')
 series('base',601,(145,166,180,188,193,198,204,213),'plank',mode='figure',span=254)
