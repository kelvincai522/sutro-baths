import sys
sys.path.insert(0,'.')
import numpy as np
from gestures import role,fingerbasis
from catchturn import smooth,arc,path
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize_scalar
from belay import LOOSE
a=role(443)
src=np.load('geometry/people/bm10.npz')
for k,j in enumerate([9,16]):
 s=1 if k==0 else -1
 d=np.load('pummel/bank%d.npz'%k)
 assert np.max(abs(d['rest']-src['v'][d['ii']]))<.0003
 p=a.corr[j].T@fingerbasis(a,j,-s)
 m,u,v=((d['rest']-a.sk[j,0])@p*1e3).T;u*=s
 f=d['f']
 g=d['g'].astype(float)
 t=f-LOOSE[k]
 thumb=smooth(u,34.,56.)*smooth(m,18.,67.)*smooth(m,130.,119.)
 hand=smooth(m,-92.,3.)
 print('index',k,'hand',np.sum(hand>.99),'thumb',np.sum(thumb>.9))
 # Displace the opposed thumb below the shaft during the opening.
 shift,lower=path(t,[(-1.14,0,0),(-.44,.99,.5),(-.14,4.9,2.),(.23,14.,3.),(.70,18.,8.),(.98,21.,9.),(1.49,39.,14.),(2.,36.,17.),(2.5,19.,9.),(3.1,0.,0.)],.085)
 def show(b):
  for w in [thumb>=0]:
   y=-b[:,w,1]*s*1.e3;z=148.-np.hypot(b[:,w,0],b[:,w,2])*1000
   r=np.hypot(y,z);idx=r.argmin(axis=1)
   for i in np.arange(0,len(t),4):
    if t[i]<-1. or t[i]>2.8:continue
    if r[i,idx[i]]>=21.64:continue
    print('%.2f %.1f x%.1f z%.1f m%.1f u%.1f'%(t[i],r[i,idx[i]],y[i,idx[i]],z[i,idx[i]],m[w][idx[i]],u[w][idx[i]]))
   print('---')
 def move(x,z,q):
  b=g.copy()
  b[:,:,1]-=.001*s*x[:,None]*hand[None]
  b[:,:,2]-=.001*(z[:,None]*hand[None]+q[:,None]*thumb[None])
  return b
 q=path(t,[(-1.1,0.),(-.55,3.),(-.1,15.),(.45,22.),(1.18,32.),(1.57,22.),(2.,0.)],.1)[0]
 b=move(shift,lower,q)
 show(b)
 np.save('pummel/dev%d.npy'%k,b-g)
