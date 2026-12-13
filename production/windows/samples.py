"""Display survey intensities and relief in coordinates relative to (542800,4181500)."""
from pathlib import Path
import numpy as np
import scipy.ndimage as nd
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent/'ground'
def data():return np.load(P/'point_lobos.npy',mmap_mode='r')
def make(a,b,c,d,step=20,spacing=.20,name='site.png'):
 q=data();x,y,z,i,cl,ret=q.T
 ok=(x>=a)&(x<b)&(y>c)&(y<=d)&(cl!=7)&(cl!=18)
 u=((x[ok]-a)/spacing).astype('i');v=((d-y[ok])/spacing).astype('i')
 width=round((b-a)/spacing);height=round((d-c)/spacing)
 keep=np.minimum(v,height-1)*width+np.minimum(u,width-1)
 n=width*height
 def grid(field):
  return np.bincount(keep,weights=field,minlength=n).reshape(height,width).astype('f')
 h=grid(z[ok]);k=grid(None);I=grid(np.sqrt(i[ok]))
 def ave(b,s):
  blur=lambda a:nd.gaussian_filter(a,s)
  return blur(b)/np.maximum(blur(k),.001)
 g=ave(h,.88)
 ins=ave(I,.43)
 dy,dx=np.gradient(nd.gaussian_filter(g,1.22),spacing)
 light=(.648+dx*.58+dy*.36)/np.sqrt(1.+dx*dx+dy*dy)
 order=None
 print(name,np.percentile(ins,[10,43,68,90,99]),np.percentile(g,[0,10,30,70,90,99]),flush=True)
 margin=(nd.gaussian_filter(k,2.)<.43)|(g<0)
 ins=np.sqrt(np.clip(ins/218.,0.,2.))
 u=np.clip(12.+111*ins,0,150)*(1.08+.48*np.clip(light,-.6,1))
 color=np.stack([u*1.01,u,u*.93],axis=-1)
 color[margin]=[26,46,66]
 im=Image.fromarray(np.clip(color,0,255).astype('u1'))
 w=ImageDraw.Draw(im,'RGBA')
 for v in range(a,b,step):
  col=round((v-a)/spacing)
  w.line([(col,0),(col,height)],(70,172,200,121))
  w.text((col+3,8),str(v),fill='white',stroke_width=1,stroke_fill='black')
 for v in range(c,d,step):
  row=round((d-v)/spacing)
  w.line([(0,row),(width,row)],(70,172,200,121))
  w.text((1,row+1),str(v),fill='white',stroke_width=1,stroke_fill='black')
 im.save(P/name)
if __name__=='__main__':
 make(-120,140,-80,220,20,.25)
 make(-40,80,-30,120,10,.1,'footing.png')
