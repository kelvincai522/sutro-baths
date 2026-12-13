"""Build the intertidal mesh and the band of swell incident from the west."""
from headland import *
from pathlib import Path
import json
S=D/'surf';S.mkdir(exist_ok=True)
dx=.15625;nx=1024;ny=1792
left=-150.;bottom=-90.
u0=left+dx*(np.arange(nx,dtype='f')+.5)
v0=bottom+dx*(np.arange(ny,dtype='f')+.5)
level=WATER
G=9.80665
def field():
 xx,yy=grid(v0,u0)
 p=np.column_stack((xx.ravel(),yy.ravel()))
 land=np.load(M/'coast.npz')['height']
 height=query(p,land).reshape(xx.shape)
 wt=1.-ease(xx,-142.,-96.)
 # Outside the portion of the cove covered by the ground returns the
 # incoming water is a shelf of constant depth, with a 45 m transition.
 height=mix(height,np.full_like(height,-6.41),wt)
 height=np.maximum(height,-6.41)
 # Account for the actual shape and placement of the stones on both
 # breakwaters. They interrupt the advance of water, as does the wheel pit.
 data=np.load(M/'riprap.npz')
 for (x,y,z,t),r in zip(data['p'],data['r']):
  if z>5.3:continue
  i0=max(0,int((x-r-left)/dx));i1=min(nx,2+int((x+r-left)/dx))
  j0=max(0,int((y-r-bottom)/dx));j1=min(ny,2+int((y+r-bottom)/dx))
  if i0>=i1 or j0>=j1:continue
  u=xx[j0:j1,i0:i1]-x;v=yy[j0:j1,i0:i1]-y
  f=np.maximum(0.,1.-(u*u+.779*v*v)/(r*r))
  new=(z+.72*r*np.sqrt(f))
  h=height[j0:j1,i0:i1]
  np.maximum(h,np.where(f>.025,new,h),out=h)
 pts=[(-14.21,76.93),(-21.65,85.389),(-31.41,91.146),(-40.575,94.649),(-46.426,95.977),(-49.48,98.236),(-51.53,101.541),(-51.77,105.665)]
 for a,b in zip(pts,pts[1:]):
  v=np.subtract(b,a)
  t=sat(((xx-a[0])*v[0]+(yy-a[1])*v[1])/(v@v))
  d2=(xx-(a[0]+t*v[0]))**2+(yy-(a[1]+t*v[1]))**2
  height[d2<1.43**2]=5.849
 # Eliminate the artificial calm patches left by the ocean-surface echoes
 # on the south shoulder. Preserve all projected outcrops.
 height=nd.gaussian_filter(height,.947)
 relative=np.clip(height-level,-7.44,5.471).astype('f')
 np.savez(S/'bed.npz',x=u0,y=v0,z=relative+level)
 relative.tofile(S/'datum.f32')
 print('bed',relative.shape,'wet cells',int((relative<0.).sum()),'floodable',int((relative<4.61).sum()),flush=True)
def waves():
 # Successive sets travel with different headings on the same shelf.
 # Frequency, direction and the amplitude determine the incoming velocity.
 a=np.array([
 [1/9.26,-13.4,.426,4.261], [1/7.91,-1.1,.364,.224],
 [1/10.83,-21.9,.319,2.137],[1/6.75,6.19,.239,1.4],
 [1/10.11,2.93,.141,5.628],[1/8.16,-31.7,.21,5.2],
 [1/6.31,-8.76,.202,4.23],[1/5.63,-23.6,.116,3.1],
 [1/5.81,12.42,.138,3.525],[1/5.611,-42.93,.096,1.667],
 [1/4.32,6.8,.154,2.132],[1/4.03,27.71,.083,2.038],
 [1/3.67,-22.3,.128,.014],[1/3.111,-14.828,.082,1.127],
 [1/2.921,32.949,.062,3.418],[1/2.53,2.313,.068,5.171],
 [1/2.041,-39.888,.061,4.712],[1/1.76,14.217,.059,5.78],
 [1/1.83,-28.154,.062,1.177],[1/1.647,-13.728,.054,4.147],
 [1/1.4,11.59,.044,3.32],[1/1.46,-4.84,.042,3.86]])
 omega=a[:,0]*np.pi*2.;kx=omega/np.sqrt(G*7.44)
 angle=np.deg2rad(a[:,1]);mag=1.246*a[:,2]
 c=np.cos(angle);s=np.sin(angle)
 packet=np.column_stack((kx*c,kx*s,omega,mag,np.array(a[:,3]))).astype('f')
 np.save(S/'wave.npy',packet)
 packet.tofile(S/'wave.f32')
 print('Incident significant height',4*np.sqrt(np.sum(mag**2)*.5),'m',flush=True)
if __name__=='__main__':field();waves()
