"""Trace parted facial hair on the performer's own neutral surface, in mm."""
from faceanalysis import a,q,p,mask,b
from pathlib import Path
from scipy.interpolate import CubicSpline
import numpy as np
def locations(Q,F,X,Z,code='xz'):
 points=Q[F]
 if code=='xz':
  valid=(points[:,:,1].max(1)<-106)&(points[:,:,2].max(1)>Z.min()-1.2)&(points[:,:,2].min(1)<Z.max()+1.2)
 else:
  valid=(points[:,:,1].max(1)<15)&(points[:,:,2].max(1)>Z.min()-1.2)&(points[:,:,2].min(1)<Z.max()+1.2)
 R=F[valid]
 tri=Q[R];base=tri[:,0];v1=tri[:,1]-base;v2=tri[:,2]-base
 denom=v1[:,0]*v2[:,2]-v2[:,0]*v1[:,2]
 out=[]
 for i in range(0,len(X),168):
  x=(X[i:i+168,None]-base[:,0]);z=(Z[i:i+168,None]-base[:,2])
  u=np.divide(x*v2[:,2]-z*v2[:,0],denom,where=abs(denom)>1e-8,out=np.full_like(x,-1.))
  v=np.divide(z*v1[:,0]-x*v1[:,2],denom,where=abs(denom)>1e-8,out=np.full_like(x,-1.))
  y=base[:,1]+u*v1[:,1]+v*v2[:,1]
  ok=(u>=-.00001)&(v>=-.00001)&(u+v<=1.00001)
  w=np.where(ok,y,999)
  j=w.argmin(-1)
  uu=u[np.arange(len(j)),j];vv=v[np.arange(len(j)),j]
  out.append(np.column_stack((w.min(-1),R[j],1.-uu-vv,uu,vv)))
 return np.vstack(out)
v=a['934']*1000.
trim=a['t934']*1000.
rng=np.random.default_rng(526232)
u=rng.uniform;r=rng.normal
length=10
t=np.linspace(0.,1.,length)[None,:]
def shape(total,side):
 # Roots in the skin above the vermilion border. More short hairs near the
 # lip, with the longer shafts swept past those towards the corner.
 lane=(np.arange(total)+u(.0,1.,total))/total
 freq=lane*13.71+.4272*side
 depth=u(.0,1.,total)
 ox=.19+29.8*lane**.979+r(0.,.367,total)
 oz=658.2-11.39*lane**1.4-8.75*depth*(1.-.52*lane)-r(0.,.79,total)
 oz=np.maximum(oz,641.46+u(0.,1.,total))
 X=ox*side
 patch=locations(v,p,X,oz)
 assert np.max(patch[:,0])<-136
 loc=(v[np.int32(patch[:,1:4])]*patch[:,4:,None]).sum(axis=1)
 assert np.abs(loc[:,[0,2]]-np.column_stack((X,oz))).max()<1.e-4
 direction=np.sin(9*freq)*.54
 strands=u(.89,1.099,total)
 tx=ox+strands*(.381+19.94*lane**.832)*(1.-.432*depth)+r(0.,.865,total)
 tx=np.maximum(tx,ox+u(.018,.611,total))
 tz=638.02+1.59*np.cos(3.*lane)+1.795*(lane-.3)**2-5.781*lane**1.61
 tz+=1.26*np.sin(3.177*lane-.23)+.598*side*lane+r(.0,1.147,total)+direction+2.54*depth
 tx+=side*1.423*lane
 # A few shorter, kinked hairs at the edges.
 short=u(.0,1.,total)<.129
 tx[short]=ox[short]+(tx[short]-ox[short])*u(.414,.82,short.sum())
 tz[short]+=u(.28,2.273,short.sum())
 x=ox[:,None]*(1.-t)+tx[:,None]*t
 x+=np.sin(t*np.pi)*(direction[:,None]+.79*r(0.,1.,(total,1)))+.183*np.sin(8.34*t+freq[:,None])*t
 z=oz[:,None]*(1.-t)+tz[:,None]*t
 z+=np.sin(np.pi*t)*((.51+3.158*lane[:,None]**.871)+.758*r(0.,.696,(total,1)))
 z+=.181*t*np.sin(17.61*t+freq[:,None]*4.)
 # Interpolate the lip boundary close to the middle. A lock still covers
 # the skin as it flares out beyond the corner of the mouth.
 ycurve=CubicSpline([0.,5.,10.,15.,20.,25.,30.,35.,40.,45.,50.,57.],[-166.4,-166.3,-164.,-160.7,-155.6,-150.3,-147.3,-146.4,-141.6,-135.1,-129.4,-119.3])
 y=ycurve(np.abs(x))+(loc[:,1,None]-ycurve(np.abs(ox[:,None])))*(1.-t)**1.26
 h=(10.665-6.643*depth-1.337*lane+r(0.,.959,total))[:,None]
 y-=np.sin(2.107*t)*h+np.sin(6.27*t+freq[:,None])*.429*t
 y[:,0]+=.135
 centre=np.stack([x*side,y,z],axis=-1)
 radius=(u(.148,.401,(total,1))+.054*np.cos(freq[:,None]))*(1.-t**2.71*.852)*(1.-.284*lane[:,None])
 thin=u(0.,1.,total)<.563
 radius[thin]*=u(.38,.81,(thin.sum(),1))
 colors=rng.choice([0,1,2,3,4],size=total,p=[.20,.36,.29,.13,.02])
 return centre,radius,colors,patch[:,1:4],patch[:,4:],loc
vlist=[];flist=[];rootlist=[];ilist=[];wlist=[];loclist=[];materials=[];count=0
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-9)
def tubes(c,r,col,idx,weights,anchor):
 global count
 n,k,_=c.shape
 d=unit(np.gradient(c,axis=1))
 a=unit(np.cross(d,np.array([0.,1.,0.])))
 b=np.cross(d,a)
 ang=(2.*np.pi/3.)*np.arange(3)[None,None,:,None]+u(0.,np.pi,(n,1,1,1))
 tri=c[:,:,None,:]+r[:,:,None,None]*(a[:,:,None,:]*np.cos(ang)+b[:,:,None,:]*np.sin(ang))
 ids=count+np.arange(n*k*3).reshape(n,k,3)
 faces=np.stack((ids[:,:-1],np.roll(ids[:,:-1],-1,axis=2),np.roll(ids[:,1:],-1,axis=2),ids[:,1:]),axis=-1).reshape(-1,4)
 flist.append(faces)
 materials.append(np.repeat(col,(k-1)*3))
 vlist.append(tri.reshape(-1,3))
 count+=n*k*3
 ilist.append(idx);wlist.append(weights);loclist.append(anchor)
 rootlist.append(np.repeat(np.arange(n)+sum(len(j) for j in ilist[:-1]),k*3))
for sign in (-1,1):
 tubes(*shape(791,sign))
# Distance to the side of the temple in a local chart of the face.
hair=q['f'][q['mi']==list(q['materials']).index('hair')]
crown=np.vstack((p,hair))
def sidepoint(y,z,sign):
 X,Z=y.flatten(),z.flatten()
 surf=v[:,[1,0,2]].copy()
 surf[:,1]*=-sign
 xp=locations(surf,crown,X,Z,'yz')[:,0].reshape(y.shape)
 return -sign*xp
retouch=trim.copy()
for k in range(7,37):
 ids=np.flatnonzero(b==k)
 w=5 if len(ids)==90 else 4
 strand=trim[ids].reshape(-1,w,3)
 sign=np.sign(strand[1,1,0])
 # Keep the shape of each lock, dampen the crest, then press the lock
 # down towards the side of the head. Pin both ends against the hair cap.
 mid=strand.mean(1)
 z=mid[:,2].copy();y=mid[:,1].copy()
 q0=np.linspace(0.,1.,len(y))
 if w==4:
  y+=4.66+2.47*np.sin(q0*1.04*np.pi)
  z+=.645*np.cos(q0*7.9)
 else:
  y+=1.15
 x=sidepoint(y,z,sign)
 sel=np.abs(x)<94.
 live=np.where(sel,np.abs(x),np.abs(mid[:,0]))
 if w==5:
  blend=np.interp(y,[-130.,-119.,-96.,-83.,-71.,-39.,-2.],[.15,.689,.91,.97,.61,.12,.021])
  blend*=np.interp(z,[714.,726.,742.,750.],[1.,.68,.16,.0])
 else:blend=np.ones_like(y)
 if w==4:
  live=.82*live+.18*np.roll(live,1)
  live+=.112+1.61*np.sin(np.pi*q0)+r(.0,.16,len(y))
  live[[0,-1]]-=.66
 x=sign*(live*blend+(1.-blend)*np.abs(mid[:,0]))
 # The original tuft is reused beneath the finer strands.
 if w==5:
  coverage=np.clip((z-683.)/28.,.25,1.)
  over=np.where(z<718.,np.clip((y+85.)/29.,0.,1.),0.)
  new=np.clip(np.where(sel,np.abs(sidepoint(y,z,sign)),np.abs(x)),39.,89.)
  x=sign*(new-1.45-2.4*over+.38*np.cos(q0*8.))
 else:
  x-=sign*(2.4+np.sin(3.14*q0)*.89)
 target=np.column_stack((x,y,z))
 rad=(.262 if w==5 else .356)*np.ones_like(blend)
 retouch[ids]=((strand-mid[:,None,:])*rad[:,None,None]+target[:,None,:]).reshape(-1,3)
assert np.max(np.abs(trim-retouch))<38.
# Fine strands on the temples. Interpolate shape from the outer hair cap.
from scipy.ndimage import gaussian_filter
from scipy.interpolate import RectBivariateSpline
cut=len(rootlist)
for side in (-1.,1.):
 sy=np.linspace(-132.,-11.,52);sz=np.linspace(658.,770.,46)
 gy,gz=np.meshgrid(sy,sz,indexing='ij')
 gx=sidepoint(gy,gz,side)
 gx=np.where(abs(gx)>95.,side*70.,gx)
 patch=RectBivariateSpline(sy,sz,gaussian_filter(gx,(.85,.88)))
 nb=172;ns=243
 base=u(0.,1.,(nb,1));slope=u(-1.,1.,(nb,1))
 # Hair swept back from the temple following a slanted parting.
 origin=708.25+39.4*base+2.2*slope
 land=origin+11.5+u(-6.3,9.,(nb,1))+1.6*slope
 a0=-103.-10.8*base-.18*(origin-710.)+u(-5.8,2.7,(nb,1))
 y=a0+(u(-62.,-28.,(nb,1))-a0)*t
 z=origin+(land-origin)*t+np.sin(np.pi*t)*(6.5+2.9*slope)+.88*np.sin(t*10.3+33.*base)+1.47*np.sin(4.81*t+4.2*base)
 # The nape follows a second, much narrower group of shorter hairs.
 level=u(.0,1.,(ns,1));weight=u(.0,1.,(ns,1))
 first=725.+8.7*weight+u(-3.,2.,(ns,1))
 last=687.13+3.*np.cos(np.pi*level*1.25)+u(-4.2,5.1,(ns,1))
 last+=np.where(rng.random((ns,1))<.24,u(2.,17.,(ns,1)),0.)
 z2=first+(last-first)*t+.9*np.sin(t*5.72+weight*6.36)
 y2=-98.46+level*(31.4-11.76*t)+4.*weight-2.*np.sin(t*np.pi)+5.76*t*t+1.25*np.sin(7.21*t+17.*level)
 y=np.vstack((y,y2));z=np.vstack((z,z2))
 span=patch.ev(y,z)
 depth=u(.73,3.16,(nb+ns,1))
 x=span+side*(depth*np.sin(np.pi*t)**.73-1.26*(1.-t)**3-.11*t**6+.26*np.sin(t*7.+depth*3.18))
 c=np.stack([x,y,z],axis=-1)
 rd=(.106+u(.0,.198,(nb+ns,1)))*(1.-.901*t**3)
 col=rng.choice([5,6,7,8],size=nb+ns,p=(.261,.387,.254,.098))
 tubes(c,rd,col,np.zeros((nb+ns,3)),np.zeros((nb+ns,3)),c[:,0])
x=np.vstack(vlist);r=np.vstack(loclist)
group=np.concatenate(rootlist)
old=mask(q,'hairbase')
print('trim',len(trim),'max',round(float(abs(trim-retouch).max()),3),'vertices',len(x),'roots',len(r),'faces',sum(map(len,flist)), 'old',len(old))
print('bounds',x.min(0),x.max(0))
dest=Path('arbour/roots.npz')
np.savez_compressed(dest,follow=np.float32((group<1582)),points=np.float32(x*.001),anchor=np.float32(r*.001),surface=np.int32(np.vstack(ilist)),weight=np.float32(np.vstack(wlist)),group=np.int32(group),faces=np.int32(np.vstack(flist)),material=np.int32(np.concatenate(materials)),whiskers=old,rest=np.float32(trim*.001),setback=np.float32((retouch-trim)*.001))
