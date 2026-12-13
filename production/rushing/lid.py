"""Minimum distance between each fluid column and the actual animated suit.
The moving stencil follows the pelvis (local origin), then transfers onto
the arc-length grid at the much shorter pressure integration steps.
"""
from fields import *
from numba import njit
from math import floor,ceil
import argparse

@njit(cache=True)
def sweep(q,faces,z):
 n,m=z.shape
 for a,b,c in faces:
  x0,y0,h0=q[a];x1,y1,h1=q[b];x2,y2,h2=q[c]
  if min(h0,h1,h2)>.164: continue
  i0=max(0,ceil(min(x0,x1,x2)))
  i1=min(n,floor(max(x0,x1,x2))+1)
  j0=max(0,ceil(min(y0,y1,y2)))
  j1=min(m,floor(max(y0,y1,y2))+1)
  if i1<=i0 or j1<=j0:continue
  x1-=x0;y1-=y0;x2-=x0;y2-=y0
  det=x1*y2-y1*x2
  if abs(det)<1.e-10: continue
  for i in range(i0,i1):
   p=i-x0
   for j in range(j0,j1):
    r=j-y0
    u=(p*y2-r*x2)/det
    v=(r*x1-p*y1)/det
    if min(u,v,1.-u-v)<-1.e-7: continue
    value=h0*(1.-u-v)+h1*u+h2*v
    if value<z[i,j]:z[i,j]=value
 return z

def capture(folder):
 data=np.load(folder/'contact.npz')
 shell=np.load(folder/'underside.npz')
 hip=data['hip']
 tri=shell['f'].astype('i')
 v=shell['v']
 assert len(hip)==len(v)==len(LOC)
 if 'frames' in data: assert np.allclose(data['frames'],LOC+OFFSET)
 if 'frames' in shell:assert np.allclose(shell['frames'],LOC+OFFSET)
 assert tri.max()<v.shape[1] and tri.min()>=0
 print('Using evaluated rider mesh',v.shape,tri.shape,flush=True)
 q=flatten(hip)
 d=24.*np.gradient(q,.25,axis=0)
 poses=np.column_stack((q[:,:2],d[:,:2]))
 return poses,v,tri

def raster(spec,folder,aa=2):
 p,x,y,dx,dy,sag,cf=spec
 poses,mesh,tri=capture(folder)
 width=round(1.528/dx)
 s=-.420+np.arange(width)*dx
 dest=np.empty((len(poses),width,len(y)),np.float32)
 for k,(pose,v) in enumerate(zip(poses,mesh)):
  out=np.full((width*aa,len(y)*aa),.185)
  pos=s+pose[0]
  if pos[0]<.056 and pos[-1]>x[0]:
   v=flatten(v.astype('d'))
   v[:,0]=((v[:,0]-pos[0])/dx+.5)*aa-.5
   v[:,1]=((v[:,1]-y[0])/dy+.5)*aa-.5
   out=sweep(v,tri,out)
  z=np.interp(pos,x,sag)[:,None]+profile(pos)[2][:,None]*cf
  z=out.reshape(width,aa,len(y),aa)-z[:,None,:,None]
  # Average the submerged fraction before transfer to avoid bias towards a
  # single low corner along steep sides of the two heels.
  film=np.where(z<.015,z,np.minimum(z,.022)+(z-.022).clip(0.)*.83)
  high=np.mean(film,axis=(1,3))
  aperture=np.mean(np.minimum(film,.022),axis=(1,3))
  dest[k]=np.clip(np.where(aperture<.020,aperture,high),.000358,.119)
  if not k%4:
   low=dest[k].min(axis=1)
   pad=((pos>=x[0])&(pos<=0.))
   if not any(pad):continue
   def mark(part):
    if not any(part):return '-'
    return '%5.2f'%(1000.*np.min(low[part]))
   print('%5.0f hip %7.3f  speed %5.2f m/s   low mm %s  %s  %s   <4 mm  %5.1f cm²    <12 mm  %5.1f cm²'%(
    LOC[k],pose[0],pose[2],mark(pad&(s<.18)),mark(pad&(s>=.18)&(s<.48)),mark(pad&(s>=.48)),
    np.sum(dest[k,pad]<.004)*dx*dy*1e4,np.sum(dest[k,pad]<.012)*dx*dy*1e4),flush=True)
 export(p,poses,dest,dx,dy)
 return dest
def test():
 n=11
 q=np.array([[1.,1.,.001],[6.,1.,.006],[1.,5.,.013],[3.,4.,.057],[3.,3.,.025],[0.,2.,.048]])
 out=sweep(q,np.array([(0,1,2),(3,4,5)],np.int32),np.ones((n,n)))
 assert abs(out[3,2]-.006)<1.e-10 and abs(out[1,5]-.013)<1.e-10 and out[9,9]==1.
 r=np.linspace(-EDGE+.112,.311,128)
 h=np.ones_like(r)*.076
 q=point(r,.166,h)
 a=flatten(q)
 assert abs(a[:,0]-r).max()<1.e-5 and abs(a[:,2]-h).max()<1.e-5
 print('Projection tests passed.')
if __name__=='__main__':
 arg=argparse.ArgumentParser()
 arg.add_argument('key',nargs='?',default=None)
 arg.add_argument('--folder',default=ROOT/'hazel2',type=Path)
 arg.add_argument('--n',default=1072,type=int)
 arg.add_argument('--m',default=118,type=int)
 arg.add_argument('--aa',default=2,type=int)
 a=arg.parse_args()
 test()
 if a.key:raster(case(a.key,a.n,a.m),a.folder,a.aa)
