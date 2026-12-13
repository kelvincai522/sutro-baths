"""Height of the thin film of water on the planks, with footprints timed to each crossing."""
import numpy as np
import cv2
from pathlib import Path
from spec import *
cv2.setNumThreads(4)
r=np.random.default_rng(48137)
u=r.uniform
R=108; x0=19; y0=18; nx,ny=R*29,R*64
def grid(w,h,kind):
 f=r.standard_normal((h,w),dtype='f')
 return cv2.resize(f,(nx,ny),interpolation=kind)
def moisture():
 m=grid(19,32,cv2.INTER_CUBIC)*.171+.126*grid(76,142,cv2.INTER_CUBIC)+.057*grid(265,377,cv2.INTER_CUBIC)
 m+=.038*grid(691,934,cv2.INTER_LINEAR)
 x=x0+np.arange(nx,dtype='f')[None,:]/R;y=y0+np.arange(ny,dtype='f')[:,None]/R
 dist=np.minimum(abs(22.-x),abs(22.-y))
 for t in DIVIDERS:dist=np.minimum(dist,np.maximum(24.-x,abs(y-t)))
 m+=.1+.218*np.exp(-dist*.873)+.067*np.sin(.927*x+1.282*y)
 return m
m=moisture();left=np.zeros_like(m)
age=np.zeros_like(m)+1.0
def wet(x,y,w,h,gain,angle=0,print_time=None):
 # Work in local metres within the active rectangle.
 rad=int(2.256*R*max(w,h))
 ix=round((x-x0)*R);iy=round((y-y0)*R)
 rr=slice(max(0,iy-rad),min(ny,iy+rad+1))
 cc=slice(max(0,ix-rad),min(nx,ix+rad+1))
 if iy+rad<0 or ix+rad<0 or ix-rad>=nx or iy-rad>=ny:return
 a=(np.arange(cc.start,cc.stop,dtype='f')-ix)[None,:]/R
 b=(np.arange(rr.start,rr.stop,dtype='f')-iy)[:,None]/R
 u=a*cos(angle)+b*sin(angle);v=-a*sin(angle)+b*cos(angle)
 q=np.exp(-((u/w)**2+(v/h)**2)**1.347)*gain
 if print_time==None:m[rr,cc]+=q
 else:
  on=q>left[rr,cc]
  age[rr,cc][on]=print_time;left[rr,cc][on]=q[on]
def track(x,y,a,sign=1,gain=.47,t=None):
 # heel, outside arch, metatarsal and toe pads
 a+=sign*.0982
 def part(d,k,w,h,g):
  wet(x+d*cos(a)+k*sin(a),y+d*sin(a)-k*cos(a),w,h,g*gain,a,t)
 for d,k,w,h,g in [(0,-.08,.033,.042,1),(.019*sign,-.014,.021,.081,.866),(.006*sign,.051,.052,.049,1.)]:part(d,k,w,h,g)
 for j in range(5):
  size=.016-j*.00152
  part((- .034+.02*j)*sign,.112-.0057*j,size,size*1.33,1.14)
def droplets(x,y,w,d,count):
 for i in range(count):
  a=r.normal(x,w);b=r.normal(y,d)
  s=u(.004,.027)**1.13
  wet(a,b,s,u(.72,1.22)*s,u(.146,.865),u(-pi,pi))
# Pools gather at the ladders, slide stiles and broad steps.
for x,y in [(22.395,a) for a in [25.6,32.31,46.65,53.56,60.36,72.41]]+[(28.89,21.587),(30.571,21.847),(20.834,37.514)]+[(22.667,y) for x,y,*_ in SLIDES[2:]]+[(34.265,22.641),(24.31,22.783),(31.882,24.04),(23.915,27.083)]:
 wet(x,y,u(.419,.811),u(.441,1.13),u(.247,.642),u(-pi,pi))
 droplets(x,y,.567,.878,145)
for j in range(271):
 if j%3==1:x,y=u(21.805,24.63),u(25,79)
 elif j%3==2:x,y=u(23.,46.),u(20.461,31.46)
 else:x,y=u(24.,46.),r.choice(DIVIDERS)+u(-.36,.361)
 wet(x,y,u(.072,.283),u(.087,.573),u(.128,.467),u(-pi,pi))
 droplets(x,y,.136,.267,22)
for x,y,a,n in [(22.718,27.162,pi,7),(29.325,21.453,pi,13),(31.072,23.483,1.72,9),(30.471,30.,2.17,7),(24.543,23.333,2.41,8),(46.201,25.812,-1.7518,17),(21.145,37.45,1.47,6),(22.44,46.74,.082,5),(22.612,70.273,.035,6)]:
 for i in range(n):
  s=(-1)**i;d=u(.529,.647);x+=d*sin(a);y-=d*cos(a)
  track(x+s*.12*cos(a),y+s*.12*sin(a),a+u(-.116,.128),s,.46-.218*i/n)
for key in ['sun','deck','planks']:
 d=np.load('geometry/perf/'+key+'_touch.npz')
 for pts,kind in zip(d['p'],d['types']):
  if kind!='walk':continue
  for s,i in [(1,11),(-1,12)]:
   toe=pts[:,i]
   f=np.where((toe[:,2]<D+.082)&(toe[:,2]>D-.137)&(np.linalg.norm(np.gradient(toe[:,:2],axis=0),axis=1)<.0161))[0]
   for g in np.split(f,np.where(np.diff(f)>1)[0]+1):
    if len(g)<5:continue
    k=g[0];j=max(k-11,0);l=min(k+18,1440)
    v0=pts[l,0]-pts[j,0]
    if np.linalg.norm(v0[:2])<.139:continue
    a=np.arctan2(v0[0],-v0[1])
    k=g[min(3,len(g)-1)]
    x,y=toe[k,:2]
    track(x-.124*sin(a),y+.124*cos(a),a,s,u(.48,.83),min(.995,k/1440.))
# Slightly break up the boundaries, with minute capillary marks between boards.
n=grid(1438,2854,cv2.INTER_LINEAR)
m*=1+.232*n
m=cv2.GaussianBlur(m,(5,5),.547)
m=np.clip((m-.065)*1.241,0,1)
left=np.clip(left*1.21*(1.+n*.218),0,1)
a=np.dstack((age,left,m))[::-1]
print('Water on deck',m.mean(),m.max(),'fresh prints',np.sum(left>.16))
cv2.imwrite('art/deck.png',np.uint8(a*255+.5),[cv2.IMWRITE_PNG_COMPRESSION,4])
