from pathlib import Path
import rasterio as r,numpy as np
from PIL import Image,ImageDraw
import scipy.ndimage as ndi
P=Path(__file__).resolve().parent/'ground'
dem=r.open(P/'nearshore.tif')
def paint(X0,X1,Y0,Y1,d=1.,scale=1,step=100):
 h,w=round((Y1-Y0)/d),round((X1-X0)/d)
 z=dem.read(1,window=r.windows.from_bounds(X0,Y0,X1,Y1,dem.transform),out_shape=(h,w),resampling=r.enums.Resampling.bilinear)
 z=np.maximum(z,-4.)
 dy,dx=np.gradient(ndi.gaussian_filter(z,1))
 normal=(.7+dx*.55+dy*.17)/np.sqrt(.95+dx**2+dy**2)
 hz=.041*z
 c=np.clip(34.-z,0.,34)/34.
 rgb=(np.array([115.,132.,80.])[None,None,:]+c[:,:,None]*np.array([88,32,47]))
 rgb*=np.clip(normal,.06,1.11)[:,:,None]
 rgb*=np.where(z<1.2,.52,1.)[:,:,None]
 rgb[z<.1]=[16,40,63]
 v=np.clip(rgb,0,255).astype('u1')
 im=Image.fromarray(v).resize((scale*w,scale*h))
 f=ImageDraw.Draw(im,'RGBA')
 for x in range(X0,X1,step):
  left=round((x-X0)*scale/d)
  f.line([(left,0),(left,h*scale)],(155,225,239,78))
  f.text((left+1,5),str(x),fill='white',stroke_width=1,stroke_fill='black')
 for y in range(Y0,Y1+1,step):
  top=round((Y1-y)*scale/d)
  f.line([(0,top),(w*scale,top)],(155,225,239,88))
  f.text((0,top+2),str(y),fill='white',stroke_width=1,stroke_fill='black')
 return im,z
if __name__=='__main__':
 im,z=paint(542550,543100,4181350,4181800,scale=2,step=50)
 im.save(P/'ground.png')
 print(np.percentile(z,[0,10,20,30,55,85,99]))
