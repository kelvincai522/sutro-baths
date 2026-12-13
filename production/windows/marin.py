"""Reproject USGS National Map n38w123 into the distant coastal horizon."""
from pathlib import Path
import numpy as np,rasterio as ra,pyproj
from scipy import ndimage as nd
D=Path(__file__).resolve().parent/'ground'
path=D/'N38W123.tif'
def get():
 if not path.is_file():raise FileNotFoundError(path)
 return ra.open(path)
def prep():
 dem=get()
 print(dem.bounds,dem.crs,dem.shape)
 transform=pyproj.Transformer.from_crs(26910,dem.crs,always_xy=True)
 x=np.arange(-27000,13000,31.25)
 y=np.arange(1700,24150,31.25)
 X,Y=np.meshgrid(x,y)
 a,b=transform.transform(X+542800.,Y+4181500.)
 window=ra.windows.from_bounds(a.min()-.003,b.min()-.003,a.max()+.003,b.max()+.003,dem.transform)
 z=dem.read(1,window=window,boundless=True,fill_value=-5.)
 z=np.clip(np.nan_to_num(z,nan=-.1),-1.,2100.)
 mat=dem.window_transform(window)
 print(z.shape,mat,flush=True)
 col=(a-mat.c)/mat.a-.5
 row=(b-mat.f)/mat.e-.5
 Z=nd.map_coordinates(z,[row,col],order=1)
 # Approximate 7/6 Earth radius for atmospheric refraction.
 drop=(X**2+Y**2)/(2.*6371009.*7/6)
 # Include only the land across the strait.
 keep=(Z>1.95)&(Y>2720.+np.clip((X+1400.)*.55,0.,3400.))
 land=Z-drop
 land[~keep]=-6.
 print('MARIN',len(x),len(y),keep.sum(),'max',land.max(),'at',x[land.argmax()%land.shape[1]],y[land.argmax()//land.shape[1]])
 np.savez(D/'marin.npz',x=x.astype('f'),y=y.astype('f'),z=land.astype('f'),water=(~keep).astype('u1'))
if __name__=='__main__':prep()
