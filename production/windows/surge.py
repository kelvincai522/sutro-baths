"""Locate the sweeps of surf across the sill, under the camera and at the point."""
from seabed import *
S=D/"reef"
import json
V=18.;fps=24.
bed=np.load(S/'bed.npz')['z']
def read(i):
 f=S/'buf'/('%04d.fp16'%i)
 return np.memmap(f,dtype=np.float16,mode='r',shape=(ny,nx,4))
def sub(i,x=-129.,y=-64.,width=614,height=1168,pitch=.2):
 q=read(i)
 j0=int((y-bottom-.5*dx)/dx)-2
 i0=int((x-left-.5*dx)/dx)-2
 j1=j0+round(height*pitch/dx)+5;i1=i0+round(width*pitch/dx)+5
 return q[j0:j1,i0:i1]
regions=[('Flag',-88.,-62.,-48.,-2.5),('Southern shore',-62.,-21.,-55.,-22.6),('Intake',-61.9,-27.,83.,115.),('Point Lobos',-88.,-38.,94.,160.),('Footing',-30.,-12.,-19.,80.),('Cove',-72.,-16.,-16.5,76.4)]
slices=[]
for name,x1,x2,y1,y2 in regions:
 slices.append((slice(np.searchsorted(v0,y1),np.searchsorted(v0,y2),2),slice(np.searchsorted(u0,x1),np.searchsorted(u0,x2),2)))
def sample(i):
 a=read(i);b=read(i-2)
 vals=[]
 for seg in slices:
  h,u,v,c=np.moveaxis(a[seg].astype('f'),-1,0)
  eta=h+bed[seg]
  rise=(h-b[seg][:,:,0].astype('f'))*12.
  dy,dx0=np.gradient(eta,2*dx)
  v2=np.sqrt(u*u+v*v)
  slope=np.sqrt(dy*dy+dx0*dx0)
  # Both an advancing edge and an upwelling on impact.
  front=ease(slope,.11,.521)*ease(rise,.23,1.851)*ease(h,.076,.32)
  severe=ease(rise,1.64,5.2)*ease(v2,.94,2.47)*ease(h,.21,.59)
  back=ease(eta,.95,3.625)*ease(rise,.21,1.351)*ease(c,.74,2.61)*ease(h,.105,.321)
  em=(front+.763*severe+1.813*back)
  vals.append([np.sum(em)*dx**2*4,np.sum(ease(c,.62,2.13)*ease(h,.036,.17))*dx**2*4,np.percentile(eta[h>.145],99.7)])
 return vals
if __name__=='__main__':
 n=len(list((S/'buf').glob('*.fp16')))
 stamps=np.arange(2,min(n,860),6)
 data=np.float64([sample(i) for i in stamps])
 np.savez(S/'pulses.npz',index=stamps,data=data)
 for k,(name,*_) in enumerate(regions):
  v=data[:,k,0]
  print(name,'90th %4.1f m²'%np.quantile(v,.9),'strongest at',stamps[np.argsort(-v)[:6]],'max %.1f'%v.max(),flush=True)
 heat=data[:,:,0]/np.maximum(.1,np.quantile(data[:,:,0],.93,axis=0))
 best=[]
 for ix,start in enumerate(stamps):
  if start<201 or start+300>n:continue
  span=heat[ix:ix+48]
  quality=(span[:26,0].max()*.981+span[2:24,1].max()*.593+
           span[6:34,2].max()*.875+span[:28,3].max()*.34+
           span[27:,4].max()*1.275+span[:,5].max()*.729+span[6:28,5].mean()*1.17+
           span[25:,4].mean()*.828+span[:14,0].mean()*.583+span[:21,2].mean()*.634)
  best.append((round(float(quality),3),int(start),[int(span[:,k].argmax()*6) for k in range(6)]))
 print('Priority starts',sorted(best,reverse=True)[:6])
