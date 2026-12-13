"""Original USGS lidar returns and 1 m ground model in a common survey frame."""
from pathlib import Path
import numpy as np
import rasterio as ra
import scipy.ndimage as ndi
from samples import data
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent
D=ROOT/'ground'
W=-140
E=220
S=-124
N=308
PITCH=.20
OX,OY=542800.,4181500.
def topography(x,y):
 dem=ra.open(D/'nearshore.tif')
 b=dem.transform
 extent=(min(x)+OX-4.,min(y)+OY-4.,max(x)+OX+4.,max(y)+OY+4.)
 window=ra.windows.from_bounds(*extent,b)
 z=dem.read(1,window=window,boundless=True,fill_value=-8.)
 z[z<-10]=-1.
 ok=np.isfinite(z)
 if not ok.all():z[~ok]=-.1
 xs=(x+OX-extent[0]-.5)/b.a
 ys=(y+OY-extent[3]+.5)/b.e
 return ndi.map_coordinates(z,np.meshgrid(ys,xs,indexing='ij'),order=3,mode='nearest')
def prep():
 nx=round((E-W)/PITCH);ny=round((N-S)/PITCH)
 x=np.arange(nx)*PITCH+W+.5*PITCH;y=np.arange(ny)*PITCH+S+.5*PITCH
 terrain=topography(x,y)
 q=data()
 lx,ly,lz,lev,cat,ret=q.T
 # Eliminate water and high/low survey noise. Elevation and intensity
 # statistics use the same original subsample, retained per-cell.
 keep=(lx>W)&(lx<E-.0001)&(ly>S)&(ly<N-.0001)&(cat!=7)&(cat!=9)&(cat!=18)
 sel=np.flatnonzero(keep)
 i=((lx[sel]-W)/PITCH).astype('i');j=((ly[sel]-S)/PITCH).astype('i')
 z=lz[sel];intensity=lev[sel]
 ix=j*nx+i
 def raster(vals=None,inds=ix):
  return np.bincount(inds,weights=vals,minlength=nx*ny).astype('f').reshape(ny,nx)
 n=raster()
 h=raster(z)
 ins=raster(np.sqrt(intensity))
 def smooth(a,k=.7):
  return ndi.gaussian_filter(a,k)
 def fill(field,k,n=n):
  return smooth(field,k)/np.maximum(smooth(n,k),.00001)
 density=smooth(n,.86)
 mean=fill(h,.69)
 trust=np.clip(1.25*density,0.,1.)
 hi=np.full((ny*nx,),-10.,'f')
 np.maximum.at(hi,ix,z)
 hi=hi.reshape(ny,nx)
 lo=np.full((ny*nx,),10.,'f')
 np.minimum.at(lo,ix,z)
 lo=lo.reshape(ny,nx)
 frm=fill(ins,.84)
 frm=np.clip(frm/170.,0.,1.6)
 # Blend the measured rock line with the survey ground grid in the gaps.
 z=terrain+(mean-terrain)*np.clip(2.3*trust,0.,1.)
 coverage=np.clip(smooth(n,2.6),0,2.)
 z=np.where(coverage<.05,terrain,z)
 z=np.maximum(z,-3.)
 print('USGS surface',z.shape,np.percentile(z,[2,25,50,90,99]),flush=True)
 np.savez(D/'ebb.npz',x=x,y=y,terrain=terrain,top=z,albedo=frm,hi=hi,lo=lo,density=coverage,n=n)
 return x,y,terrain,z,frm,coverage
def map_sheet(x,y,z,I,a,b,c,d,step,title,scale):
 j=np.searchsorted(y,[c,d])
 i=np.searchsorted(x,[a,b])
 q=z[j[0]:j[1],i[0]:i[1]][::-1]
 ins=I[j[0]:j[1],i[0]:i[1]][::-1]
 dy,dx=np.gradient(ndi.gaussian_filter(q,.88),PITCH)
 sun=(.68+dx*.62-dy*.31)/np.sqrt(1.+dx*dx+dy*dy)
 brit=np.clip(.601+sun,.05,1.601)*(.72+.31*ins)
 col=np.clip(109+q*4.,50.,164.)
 rgb=col[:,:,None]*brit[:,:,None]*[1.04,1.,.918]
 rgb[q<1.3]=[32,58,78]
 rgb[q<.21]=[23,43,62]
 img=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
 w,h=img.size
 img=img.resize((int(w*scale),int(h*scale)))
 w,h=img.size
 pen=ImageDraw.Draw(img,'RGBA')
 for yy in range(c,d,step):
  r=int(h*(d-yy)/(d-c))
  pen.line([(0,r),(w,r)],(89,217,252,75))
  pen.text((2,r-12),str(yy),fill='white',stroke_width=1,stroke_fill='black')
 for xx in range(a,b,step):
  r=int(w*(xx-a)/(b-a))
  pen.line([(r,0),(r,h)],(89,217,252,75))
  pen.text((r+2,1),str(xx),fill='white',stroke_width=1,stroke_fill='black')
 img.save(D/(title+'.png'))
 pp,qq=np.unravel_index(q.argmax(),q.shape);print(title,'high point',x[qq+i[0]],y[j[1]-pp-1],q[pp,qq],flush=True)
if __name__=='__main__':
 x,y,dem,z,I,n=prep()
 map_sheet(x,y,z,I,-90,-50,-50,10,5,'pole',3.)
 map_sheet(x,y,z,I,-90,50,-65,155,10,'cliff',1.46)
 map_sheet(x,y,z,I,-110,40,80,220,10,'point',1.46)
