"""Reconstruct surfaces, ballistic spray, and suspended air from an animated fluid grid."""
from pathlib import Path
from types import SimpleNamespace
import json,zlib,sys,os,time,math
import numpy as np
import scipy.ndimage as nd
from skimage.measure import marching_cubes
import OpenEXR
from motion import ease,mix
from secondary import secondary
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
def bake_args(prefix,k):
 src=Path('data')/(prefix+'_'+k)
 out=Path('geometry')/'spray'/(prefix+'_'+k)
 out.mkdir(exist_ok=True,parents=True)
 return SimpleNamespace(src=src,out=out,name=k,**json.loads((src/'domain.json').read_text()))
def image(a,output):
 channels={k:np.ascontiguousarray(a[::-1,:,j],dtype=np.float16) for j,k in enumerate('RGB')}
 f=OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION},channels)
 f.write(str(output))
def grid(c,f):
 raw=zlib.decompress((c.src/('%04d.v'%f)).read_bytes())
 nx,ny,_=c.shape
 a=np.frombuffer(raw,dtype=np.uint8).reshape(5,-1,ny,nx)
 return a[0].astype('f')/136.,a[1].astype('f')/189.,a[2:].view(np.int8)
def sample2(grid,pts,order=1):
 return nd.map_coordinates(grid,pts.T,order=order,mode='nearest')
def paths(c,frame,rho,cloud,U,yy,xx):
 # The heightfield follows continuous bulk motion. The overhanging liquid skin
 # is reconstructed separately and carries its velocities and aeration.
 d=c.dx;m=c.sw
 rng=np.random.default_rng(456*frame+1 if frame>=0 else 334676-frame*415)
 start=max(0,m-round(.396/d))
 Z,Y,X=rho.shape
 n0=m-start
 base=rho[start:]
 foam=cloud[start:]
 vel=U[:,start:]
 sd=nd.gaussian_filter(base,(.731,.827,.827),truncate=2.7)
 nlim=min(len(sd),n0+round(.33/d))
 up=sd[:nlim]
 # A continuous fraction-of-volume crest fitted at subcell precision.
 q=nd.uniform_filter1d(sd[:nlim],size=5,axis=0,origin=2)
 wet=(up>.462)&(q>.474)
 k=nlim-1-np.argmax(wet[::-1],axis=0)
 k=np.where(wet[0]|wet.any(axis=0),k,0)
 nxt=np.minimum(len(sd)-1,k+1)
 left=sd[k,yy,xx];right=sd[nxt,yy,xx]
 hraw=d*(k-n0+.5+np.clip((left-.465)/np.maximum(left-right,.01),0.,1.))
 hraw=nd.median_filter(np.float32(hraw),size=3)
 h=nd.gaussian_filter(hraw.clip(-.212,.114),.95)
 h0=max(1,round(.134/d))
 bucket=foam[max(0,n0-h0):min(len(sd),n0+2*h0)]
 dense=base[max(0,n0-h0):min(len(sd),n0+2*h0)]
 m0=nd.gaussian_filter(np.max(bucket,axis=0),1.086)
 # Compress the calm-field noise, preserve steep sides at the crest.
 h1=h-.091*d
 edge=np.minimum(np.minimum(xx-3,X-4-xx),np.minimum(yy-3,Y-4-yy))*d
 mask=ease(edge,.041,.533).astype('f')
 # Offset a slowly varying loss at the open surface, estimated away from the performer.
 calm=(edge>.39)&(edge<.815)
 h1-=np.median(h1[calm])*.86
 entry={'dive':17.345,'stroke':100.,'warm':47.332,'north':30.266}.get(c.name,secondary.get(c.name,(0,0,0,100.))[3])
 elapsed=frame/24.-entry
 u=(xx+.5)*d+c.x0;v=(yy+.5)*d+c.y0
 wave=np.zeros_like(h1)
 white=np.zeros_like(h1)
 impulses=[(.024,-.055,.151,1.14,.048,.114),(.229,.029,.117,1.06,.036,.081),(.475,.176,.132,1.416,.023,.136)] if c.name in ('cove','launch','rings','leap','dive') else [(.013,.442,.191,1.286,.059,.172),(.146,1.16,.224,1.18,.062,.163),(.254,1.731,.28,1.22,.051,.143),(.597,2.427,.357,1.252,.038,.137)]
 for ts,origin,ri,cs,hgt,sig in impulses:
  age=elapsed-ts
  if age<=0:continue
  ang=np.arctan2(v,u-origin)
  r=np.hypot((u-origin)*(.976 if c.name=='dive' else .887),v)+.014*np.cos(13*ang+ts*6)+.012*np.sin(7*ang+11*ts)
  width=sig*(1.+.615*age)
  e=(r-ri-cs*age)/width
  amp=ease(age,.0,.19)*np.exp(-.912*age)
  wave+=np.float32(hgt*amp*(np.exp(-e**2)-.63*np.exp(-((e+1.74)*.8)**2)+.29*np.exp(-((e+3.51)*.8)**2)))
  white+=np.float32(amp*.168*np.exp(-((e+1.41)*.669)**2)*np.exp(-age*2.6))
 activity=np.minimum(1.,np.maximum(abs(h1)/(.94*d),m0*3.18))
 h=mask*(h1*ease(activity,.085,.82)+wave)
 h=nd.gaussian_filter(h,.379)
 foamraw=mask*(1-np.exp(-2.4*m0)+white).clip(0,1)
 weight=mask*np.clip(.56*activity+.86*foamraw,0.,1.)
 water=np.stack([h,foamraw,weight],-1).astype('f')
 stem=c.out/('skin%04d'%frame)
 # Separate crests and airborne streams. Clip below the background.
 begin=n0-2
 raw=base[begin:]
 threshold=np.float32(.243 if d<.023 else .272)
 ss=nd.gaussian_filter(raw,.461,truncate=2.8)
 def empty():
  t=np.zeros((0,3),'f')
  return t,np.zeros_like(t,'i'),t,np.zeros(0,'f')
 p,f,u,mass=empty()
 if len(ss)>3 and np.max(ss[3:])>threshold:
  mask0=ss[3:].max(axis=0)>threshold*.79
  jj,ii=np.where(mask0)
  if len(ii)>0:
   xo=max(1,ii.min()-4);xe=min(X-1,ii.max()+5)
   yo=max(1,jj.min()-4);ye=min(Y-1,jj.max()+5)
   dat=ss[:,yo:ye,xo:xe]
   v,tri,normal,lvl=marching_cubes(dat,threshold,spacing=(1.,1.,1.),allow_degenerate=False,gradient_direction='descent')
   v+=np.array([begin,yo,xo])
   av=sample2(h,v[:,1:])
   cond=np.maximum((v[:,0]-n0+.5)*d-av+.77*d,0.)
   # Thin perimeter is pushed under the heightfield to make a watertight visual transition.
   hood=nd.maximum_filter(mask0,size=5)
   pick=(cond>0)&(sample2(hood.astype('f'),v[:,1:])>.243)
   tri=tri[np.any(pick[tri],axis=1)]
   if len(tri):
    idx,inv=np.unique(tri.ravel(),return_inverse=True);v=v[idx];f=inv.reshape(-1,3).astype('i')
    mass=(sample2(foam,v)/np.maximum(.025,sample2(base,v))).clip(0,1)
    u=np.stack([sample2(v0.astype('f',copy=False),v)/11. for v0 in vel],axis=1)[:,[0,1,2]]
    p=np.ascontiguousarray(v[:,[2,1,0]])*d+np.array([c.x0+.5*d,c.y0+.5*d,(-n0+.5)*d],'f')
    rim=p[:,2]-av[idx]
    p[:,2]-=np.clip(.88*d-rim,0.,d)*.71
    mass=np.clip(mass*.651+.41*ease(p[:,2],.018,.326)+.18*ease(np.linalg.norm(u,axis=1),1.27,4.7),.012,1.)
    # One small smoothing pass on the clipped skin, with no normal shrink on the base.
    if len(f)>0:
     def laplace(p,lam):
      a=f.ravel();b=np.roll(f,-1,axis=1).ravel()
      n=np.maximum(np.bincount(a,minlength=len(p)),1.)
      mean=np.stack([np.bincount(a,p[b,j],minlength=len(p))/n for j in range(3)],axis=1)
      return np.float32(p+lam*(mean-p))
     p=laplace(laplace(p,.49),-.179)
 # Emission follows upward momentum at the free surface, with water broken up to mm scale.
 # Stochastic splashes are separated from the bulk FLIP surface for efficiency.
 spawn=np.zeros((0,9),'f')
 if len(base)>n0:
  valid=((vel[2]>5)&(base>.027)&(base<1.08))
  valid[:max(1,n0-3)]=False
  ix=np.transpose(np.nonzero(valid))
  if len(ix):
   vi=tuple(ix.T);vz=vel[2][vi]/11.
   vv=vel[(slice(None),)+vi].T/11.
   speed=np.linalg.norm(vv,axis=1)
   conc=base[vi]
   foamlev=foam[vi]/np.maximum(conc,.071)
   elev=(ix[:,0]-n0+.5)*d
   w=(1-np.exp(-4*foamlev))*np.minimum(5.,speed)*np.minimum(1.8,vz)*np.clip(1.17-conc,.035,.914)**1.43
   w*=np.clip(conc*8,0.,1.)*ease(elev,-.041,.02)*ease(elev,1.6,.2)
   if np.sum(w)>0:
    val=w.sum()*d**2*.42
    n=min(1983,int(val*(15670 if c.name in ('dive','leap','cove','rings','launch') else (12120 if c.name=='stroke' else 2130))))
    if n:
     j=rng.choice(len(ix),n,replace=True,p=w/w.sum())
     p0=ix[j][:,[2,1,0]]*d+np.array([c.x0+.5*d,c.y0+.5*d,(-n0+.5)*d])+rng.normal(0,d*.42,(n,3))
     v0=vv[j]+rng.normal(0,[.51,.53,.51],(n,3))
     v0*=rng.uniform(.53,1.02,(n,1))
     v0[:,2]+=rng.uniform(.08,1.954,n)*(.983 if c.name=='dive' else (.487 if c.name=='stroke' else .641))
     v0[:,2]=np.minimum(v0[:,2],5.4)
     radii=np.clip(rng.lognormal(-6.105,.537,n),.00094,.00671)
     starttime=frame/24.+rng.uniform(-.019,.019,n)
     drag=np.clip(.32+.00304/radii,.4,2.1)
     spawn=np.column_stack((p0,v0,radii,starttime,drag))
 # Subsurface aerated wake entrained in the fluid, diffuse point layer.
 idx=np.transpose(np.nonzero((cloud[:m]>.131)&(rho[:m]>.14)))
 bubbles=np.zeros((0,8),'f')
 if len(idx):
  n=min(7800,int(len(idx)*(.58 if d<.023 else 2.8)))
  vi=idx[rng.integers(0,len(idx),n)]
  sel=tuple(vi.T)
  pos=vi[:,[2,1,0]]*d+np.array([c.x0+.5*d,c.y0+.5*d,(-m+.5)*d])+rng.normal(0,d*.5,(n,3))
  speed=U[(slice(None),)+sel].T/11.
  haze=(cloud[sel]/np.maximum(rho[sel],.024)).clip(0,1)
  rad=np.clip(rng.lognormal(-5.534,.475,n),.00136,.01145)*(.5+.79*haze)
  bubbles=np.column_stack([pos,speed,rad,haze])
 # save dimensional coordinates for the surface layer, splash velocity and particles.
 np.savez(stem,p=p.astype('f'),tri=f.astype('i'),vel=u.astype('f'),foam=mass.astype('f'),spawn=spawn.astype('f'),bub=bubbles.astype('f'))
 return water,len(p),len(f),len(spawn),len(bubbles)
def task(job):
 c,f=job
 nx,ny,_=c.shape;yy,xx=np.indices((ny,nx))
 return paths(c,f,*grid(c,f),yy,xx)
def evolve(c):
 # Disperse surface foam more slowly than height. Advection is supplied by the
 # moving fluid field, and dissipation leaves a soft trail of bubbles behind it.
 nx,ny,_=c.shape;dx=c.dx
 ncol=8;n=c.end-c.start+1;nrow=math.ceil(n/ncol)
 atlas=np.zeros((nrow*ny,ncol*nx,3),'f')
 prev=np.zeros((ny,nx),'f')
 totals=np.zeros(4,dtype=int)
 t0=time.monotonic()
 spray=[]
 with ProcessPoolExecutor(max_workers=2) as pool:
  for k,(water,*a) in enumerate(pool.map(task,[(c,i) for i in range(c.start,c.end+1)])):
   j,i=divmod(k,ncol)
   f=c.start+k
   impulse=water[...,1]
   prev=np.maximum(impulse,.955*nd.gaussian_filter(prev,.0267/dx))
   water[...,1]=np.maximum(impulse,.69*prev)
   water[...,2]=np.maximum(water[...,2],water[...,1])
   scale=ease(k,0.,3.)*ease(k,n-1,n-12)
   if c.name=='stroke':
    water[...,1]*=.79
    scale*=ease(k,0.,13.)
   water*=np.float32(scale)
   atlas[j*ny:(j+1)*ny,i*nx:(i+1)*nx]=water
   totals+=a
   d=np.load(c.out/('skin%04d.npz'%f))
   spray.append(d['spawn'])
   if k%6==0:print(c.name,f, 'λ %.1fs'%(time.monotonic()-t0),'skin,faces,drops,effervescence',a,'delta',water[...,0].min().round(3),water[...,0].max().round(3),'foam',water[...,1].max().round(2),flush=True)
 image(atlas,c.out/'interaction.exr')
 meta=vars(c).copy();meta.pop('src');meta.pop('out')
 meta.update(cols=ncol,rows=nrow)
 (c.out/'event.json').write_text(json.dumps(meta,indent=1))
 drops=np.concatenate(spray)
 np.save(c.out/'spray.npy',drops)
 print(c.name,'totals',totals,flush=True)
if __name__=='__main__':
 for name in sys.argv[2:]:evolve(bake_args(sys.argv[1],name))
