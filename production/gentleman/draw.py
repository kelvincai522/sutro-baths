import sys,os
from pathlib import Path
sys.dont_write_bytecode=True
out=Path(__file__).resolve().parent
root=out.parent
sys.path[:0]=[str(out),str(root)]
os.environ['NUMBA_NUM_THREADS']='1'; os.environ['NUMBA_CACHE_DIR']=str(out/'cache')
from PIL import Image,ImageDraw
import numpy as np
from numba import njit
from scipy.spatial.transform import Rotation
from perch import _x,_y,_z,_unit,_norm,_dot,_mv
from boweye import path as tour
cam=tour()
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
 if k==142:
  return np.array([[51,36,28],[218,153,113],[240,240,229],[105,45,37],[231,225,209],[62,43,27],[33,25,19],[76,86,92],[53,45,42],[255,246,232],[160,135,90],[245,202,111],[64,70,78],[51,45,44],[68,57,54],[57,40,30]])
 return np.array([[51,36,28],[215,159,122],[232,235,217],[119,59,47],[213,210,191],[62,43,27],[36,28,25],[191,143,102],[106,78,60],[204,162,139],[169,111,96],[218,169,136],[180,149,110],[234,185,98],[249,229,171],[99,38,43]])
def proj(v,c):
 R=_z(-c[3])@_x(90+c[4])@_z(c[5])
 p=(v-c[:3])@R
 p=p*np.array([1,-1,1])
 p[...,:2]*= -3840*c[6]/36./p[...,2:3]
 p[...,:2]+=[1920,1080]
 return p
def rail(ctr):
 a=np.array([[ctr[0]+x,79.632+y,5.875+z] for x in [-1.3,1.3] for y in [-.08,.08] for z in [-.0285,.0285]])
 tri=np.array([[0,1,4],[4,1,5],[1,3,5],[5,3,7],[2,6,3],[6,7,3],[0,4,2],[2,4,6]],int)
 return a,tri,np.tile([122,67,43],(len(tri),1))
def paint(objs,ctr,width=600,height=420,c=None,axis=None,span=None,ss=2):
 W=width*ss;H=height*ss
 canvas=np.full((H,W,3),[188,186,165],np.uint8)
 depth=np.full((H,W),-1e7,'f')
 axis=_unit(c[:3]-ctr if axis is None else np.float64(axis))
 if c is None:
  right=_unit(np.cross([0,0,1.],axis));up=np.cross(axis,right);mat=np.stack([right,-up,axis],-1)
 else:
  center=proj(ctr,c)
 light=_unit(np.array([-.82,-.49,.95]))
 fill=_unit(np.array([.66,-.66,.22]))
 for v,t,col in objs:
  if c is None:q=(v-ctr)@mat*W/span
  else:
   q=proj(v,c)-center
   q[:,:2]*=ss*(1. if span is None else width/span)
  q[:,:2]+=[W/2,H/2]
  a,b,d=t.T
  n=np.cross(v[b]-v[a],v[d]-v[a])
  nv=_unit(np.stack([np.bincount(t.ravel(),np.repeat(x,3),minlength=len(v)) for x in n.T],1))
  l=.34+.74*np.clip(nv@light,0.,1.)+.23*np.clip(nv@fill,0.,1.)+.07*np.clip(nv[:,2],0.,1.)+.16*np.clip(1.-nv@axis,0.,1.)**3*np.clip(nv[:,2]+.21,0.,1.)
  raster(np.ascontiguousarray(np.c_[q,l],'f'),np.ascontiguousarray(t,'i'),np.ascontiguousarray(col,'f'),canvas,depth)
 im=Image.fromarray(canvas)
 return im if ss==1 else im.resize((width,height),Image.Resampling.LANCZOS)
class Frames:
 def __init__(self,name,ks=(141,142)):
  self.db=np.load(out/(name+'.npz'))
  self.ks=ks
  self.tri={k:self.db[f'{k}tri'] for k in ks}
  self.mat={k:self.db[f'{k}ma'] for k in ks}
  self.col={k:palette(k)[self.mat[k]] for k in ks}
  self.w={k:self.db[f'{k}w'] for k in ks}
 def pts(self,k,f):return self.db[f'{k}p{f}'].astype(float)
 def bones(self,k,f):
  return (self.db[f'{k}R{f}']@self.db[f'{k}B{f}'])
 def poses(self,k,f):
  return self.bones(k,f)@np.linalg.inv(self.db[f'{k}rest'])
 def objs(self,f):
  for k in self.ks:
   yield self.pts(k,f),self.tri[k],self.col[k]
 def pane(self,f,mode='duo',r=True,**opts):
  rig=self.bones(142,f)
  center=rig[3,:3,3]+[0,-.08,.026]
  if mode=='duo':center[0]-=.33
  if mode=='hand':center=self.pts(142,f)[self.w[142][:,9]>.94].mean(0)
  if mode=='arm':center=.48*rig[7,:3,3]+.52*rig[9,:3,3]
  objs=list(self.objs(f))
  if r:objs.append(rail(center))
  if opts.get('axis',None) is None:opts.update(c=cam[int(f)-1])
  im=paint(objs,center,**opts)
  ImageDraw.Draw(im).text((6,6),str(f),fill=(247,248,226),stroke_width=1,stroke_fill=(32,28,25))
  return im
def sheet(name,frames,output,n=3,**opts):
 sheets=[Frames(a) for a in ([name] if type(name)==str else name)]
 ims=[s.pane(f,**opts) for f in frames for s in sheets]
 w,h=ims[0].size
 img=Image.new('RGB',(w*n,h*((len(ims)+n-1)//n)))
 for j,im in enumerate(ims):img.paste(im,(j%n*w,j//n*h))
 img.save(out/(output+'.jpg'),quality=96)
 return img
if __name__=='__main__':
 sheet('base',range(955,1031,5),'duobase',n=3,width=500,height=320,span=670)
 sheet('base',range(955,1031,5),'handbase',mode='hand',n=4,width=345,height=300,span=170,r=False)
