import numpy as np, math, ctypes,sys
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE.parent),str(HERE.parent.parent)]
lib=ctypes.CDLL(str(HERE/'raster.so'))
lib.raster.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)
sun=unit(np.array([-1.,-.535,.702]))
def render(v,vscreen,mesh,observer,w,h,kind='lit',aa=2):
 tri=mesh['tri']
 bg=np.array([.466,.557,.667])
 light=np.array([1.5,1.27,1.05])
 c=mesh['c'][mesh['mat']]
 if kind=='ink':
  bg=np.array([.97,.97,.97])
  lit=np.ones((len(tri),3,3),'f')*.006
 elif kind=='flat':
  lit=np.repeat(c[:,None,:],3,axis=1)
 else:
  vv=v[tri];fn=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0])
  norm=unit(np.column_stack([np.bincount(tri.ravel(),weights=np.repeat(fn[:,k],3),minlength=len(v)) for k in range(3)]))
  n=norm[tri]*np.where((np.einsum('ij,ij->i',fn,observer-vv[:,0])<0)[:,None,None],-1.,1.)
  fill=.22+.34*(.5+.5*n[:,:,2:])
  d=np.clip(n@sun,0.,1.)[:,:,None]
  lit=(c[:,None,:]*(d*light+fill*np.array([.9,.985,1.095]))+.017)
 screen=np.ascontiguousarray(vscreen*[aa,aa,1],dtype='f')
 col=np.ascontiguousarray(lit,'f')
 img=np.empty((h*aa,w*aa,3),'f');img[:]=bg
 z=np.full((h*aa,w*aa),10000.,'f')
 lib.raster(len(tri),tri.ctypes.data,screen.ctypes.data,col.ctypes.data,h*aa,w*aa,img.ctypes.data,z.ctypes.data)
 return img.reshape((h,aa,w,aa,3)).mean((1,3))
def pict(im):
 out=np.uint8(np.clip(im,.0,1.)**.45455*255+.5)
 return Image.fromarray(out)
class Scene:
 def __init__(self,name):
  self.name=name
  self.mesh=[dict(np.load(HERE/name/('mesh%d.npz'%i))) for i in [3,4,0,1,2]]
 @lru_cache(maxsize=64)
 def raw(self,f):
  return dict(np.load(HERE/self.name/('fr%07.3f.npz'%f)))
 def frame(self,i,f,orient='shot',w=360,h=220,zoom=1.,off=(0,0),kind='lit',aa=2,focus=None,data=False):
  I=[3,4,0,1,2][i]
  raw=self.raw(f)
  m=raw['model%d'%I];v=raw['body%d'%I].astype('d')
  eye=raw['eye']
  if orient=='shot':
   v=v@m[:3,:3].T+m[:3,3]
   q=(v-eye)@raw['mat']
   center=(m[:3,3]-eye)@raw['mat']
   focus=((center[0]/-center[2],center[1]/center[2]) if focus is None else focus)
   px=np.column_stack((q[:,0]/-q[:,2],q[:,1]/q[:,2]))-focus
   screen=np.column_stack((px*raw['lens']*3840./36.*zoom+[w/2,h/2]+off,-q[:,2]))
  else:
   if orient=='top':direction=[0,0,1];right=[1,0,0]
   if orient=='side':direction=[1,0,0];right=[0,1,0]
   if orient=='front':direction=[0,-1,0];right=[1,0,0]
   if orient=='below':direction=[0,0,-1];right=[-1,0,0]
   if orient=='rear':direction=[.35,1,.194];right=[-1,.35,0]
   if orient=='quarter':direction=[1,-1.55,.6];right=[1.55,1,0]
   eye=10*unit(np.array(direction));side=unit(np.array(right));up=unit(np.cross(eye,side))
   screen=np.column_stack((v@side*zoom+w/2,-v@up*zoom+h/2,-v@eye))
  if data:return v,screen,self.mesh[i],eye,focus
  return render(v,screen,self.mesh[i],eye,w,h,kind,aa)
 def blur(self,i,f,**kw):
  focus=self.frame(i,f,data=True)[-1]
  return sum(w*self.frame(i,f+t,focus=focus,**kw) for t,w in [(-.1235,.25),(0,.5),(.1235,.25)])
 def grid(self,cells,cols,title,w,h,zoom=1.,orient='shot',kind='lit',aa=2,blur=False):
  H=math.ceil(len(cells)/cols)
  img=Image.new('RGB',(cols*(w+1),H*(h+2)),(38,47,58));draw=ImageDraw.Draw(img)
  for j,(i,f) in enumerate(cells):
   p=j%cols*(w+1),j//cols*(h+2)
   kwargs=dict(w=w,h=h,zoom=zoom,orient=orient,kind=kind,aa=aa)
   small=self.blur(i,f,**kwargs) if blur else self.frame(i,f,**kwargs)
   img.paste(pict(small),p)
   if h>72:draw.text((p[0]+4,p[1]+3),'%d.%03d'%(i+1,f),(34,50,65))
  img.save(HERE/(self.name+'_'+title+'.png'))
if __name__=='__main__':
 sc=Scene(sys.argv[1])
 sc.grid([(i,f) for f in range(83,119,2) for i in [0,1]],6,'pair',273,156,2.1)
 sc.grid([(i,f) for f in (203,220,225,230,234,240,244,247,251,255,258,261,265,269,273,277,281,285,288) for i in [2,3,4]],6,'trio',220,148,2.55)
 sc.grid([(0,f) for f in [78,85,87,89,91,93,95,97,102,110]],2,'top',635,329,410,'top')
 sc.grid([(0,f) for f in range(81,99)],3,'front',502,317,330,'front')
 sc.grid([(0,f) for f in [78,85,87,89,91,93,95,97,102,110]],2,'below',635,329,410,'below')
