"""Bound the likely shape of the submerged reef using the modern NOAA grid.
The CA DEM in this area interpolates to a much shallower cove than the
unconstrained underwater slope. It is neither a historical sounding nor
a map of individual shoals. Preserve the scanned areas and built revetment.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from seabed import *
import rasterio
from pyproj import Transformer
import scipy.ndimage as ndi
import cv2
cv2.setNumThreads(1)
from time import time
S2=D/'reef'
def grid_data():
 print('reading NAVD88',flush=True)
 xx,yy=grid(v0,u0)
 tr=Transformer.from_crs(26910,4269,always_xy=True)
 with rasterio.open(D/'cudem.tif') as src:
  tx,ty=tr.transform(xx.astype('d')+542800.,yy.astype('d')+4181500.)
  col,row=~src.transform*(tx,ty)
  i=int(col.min())-4;j=int(row.min())-4
  w=int(col.max())+6-i;h=int(row.max())+6-j
  tile=src.read(1,window=((j,j+h),(i,i+w)))
  sampled=ndi.map_coordinates(tile,[row-j-.5,col-i-.5],order=3)
 assert np.isfinite(sampled).all() and sampled.min()>-15.5
 np.save(S2/'depthmodel.npy',sampled)
 return sampled
def shoal():
 S2.mkdir(exist_ok=True)
 xx,yy=grid(v0,u0)
 model=grid_data()
 # A bounded estimate, weighted toward the shallower DEM. Where the modern
 # shoreline intersects the old structure keep the measured-alignment toe.
 # Maintain a uniform entrance shelf under the west boundary driver.
 survey=np.load(S/'bed.npz')['z']
 mod=np.minimum(-.092,model)
 t=np.minimum(survey,-.092)
 rng=np.random.default_rng(78384)
 def field(x,y,angle):
  a=rng.normal(size=(round(300/y),round(390/x))).astype('f')
  v=(xx*np.cos(angle)-yy*np.sin(angle)+235.)/x
  u=(xx*np.sin(angle)+yy*np.cos(angle)+218.)/y
  return cv2.remap(a,v.astype('f'),u.astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
 flex=field(13.67,40.72,-1.1)
 wide=field(5.72,19.77,-.815)
 ridge=field(1.76,8.16,-.881)
 fac=.473*flex+.256*wide+.129*ridge
 fac+=field(.746,2.925,-.653)*.068
 proposed=(.689*mod+.311*t)+fac
 span=ease(-survey,.016,1.451)*ease(xx,-134.8,-109.4)
 # Keep steep banks at the cut. Below the tide line only.
 b=survey+span*(np.minimum(proposed,-.071)-survey)
 b=np.maximum(b,-6.41).astype('f')
 rel=b-level
 # Sanity checks on the actual occupied area.
 assert np.max(abs(b[survey>=.0]-survey[survey>=.0]))<.001
 for k in (S,S2):
  h=np.load(k/'bed.npz')['z'] if k==S else b
  print(k.stem,'depth limits',h.min(),h.max())
  for yy0 in [-48.,-20.,1.,38.,72.]:
   print(yy0,h[np.searchsorted(v0,yy0),np.searchsorted(u0,np.arange(-149.,-9.,12.))].round(1))
 np.savez(S2/'bed.npz',x=u0,y=v0,z=b)
 rel.tofile(S2/'datum.f32')
 a=np.load(S/'wave.npy')
 # Additional short oblique groups enter at a wider dispersion of bearings.
 a=np.concatenate([a,np.array([(2*np.pi*freq/np.sqrt(G*7.44)*np.cos(angle),2*np.pi*freq/np.sqrt(G*7.44)*np.sin(angle),2*np.pi*freq,amp,phase) for freq,angle,amp,phase in zip(1./rng.uniform(1.78,4.39,14),rng.uniform(-.945,.732,14),rng.uniform(.024,.087,14),rng.uniform(0.,2.*np.pi,14))])]).astype('f')
 np.save(S2/'wave.npy',a)
 a.tofile(S2/'wave.f32')
 print('Estimated significant wave height',4.*np.sqrt(np.sum(a[:,3]**2)*.5),'m',flush=True)
if __name__=='__main__':shoal()
