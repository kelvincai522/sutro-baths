"""Bake secondary water motion, mapping skinned performers to small local staggered grids."""
from chutes import *
from secondary import secondary
import ctypes as ct
from ctypes import c_float as F,c_int as I,c_void_p as V
import time
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
from scipy.interpolate import CubicSpline
import argparse
sim=ct.CDLL(str(Path('foam/flip.so').resolve()))
sim.create.argtypes=[I,I,I,I,F,F,I,F,F,F]
sim.trim.argtypes=[V,I]
sim.step.argtypes=[V,I,I,F,F]
sim.extract.argtypes=[I,I,V,V]
def ensure(i):
 if i!=0:raise RuntimeError('Simulation error '+str(i))
def body_proxy(b,origin,angle):
 theta=Rz(-angle/deg)
 def cv(p):
  return mv(theta,p-v3(*origin,0))
 def bone(i,offset=(0,0,0)):
  return cv(b.point(i,b.s*np.asarray(offset)))
 caps=[]
 def bar(p,q,r,u=None,stretch=0.):
  t=q-p
  a=np.column_stack([p-t*stretch,np.full(len(p),b.s*r)])
  z=np.column_stack([q+t*stretch,np.full(len(q),b.s*(r if u is None else u))])
  caps.append(np.stack([a,z],axis=1))
 # Shoulder and clavicles
 bar(bone(7),bone(14),.071)
 for sign in (-1,1):
  i=7 if sign==1 else 14
  bar(bone(i),bone(i+1),.064,.045)
  bar(bone(i+1),bone(i+2),.047,.032)
  q=cv(b.point(i+2,b.B[i+2]*1.384))
  bar(bone(i+2),q,.037,.032)
  bar(bone(i+3),bone(i+4),.094,.059)
  bar(bone(i+4),bone(i+5),.061,.036)
  bar(bone(i+5),bone(i+5,(0,-.139,-.031)),.048,.033)
  # Torso in three tapered sections
  bar(bone(0,(sign*.056,-.004,.011)),bone(2,(sign*.048,-.038,-.055)),.114,.1)
  bar(bone(2,(sign*.048,-.038,-.055)),bone(3,(sign*.058,-.074,.121)),.105,.12)
 bar(bone(10),bone(17),.111)
 bar(bone(4),bone(5),.065)
 bar(bone(5,(0,-.033,.024)),bone(5,(0,-.011,.111)),.085,.092)
 return np.stack(caps,axis=1)
def reload_pose(series,i):
 d=np.load('geometry/perf/'+series+'.npz')
 m=json.load(open('geometry/perf/'+series+'.json'))['people'][i]
 k=str(i)+'_'
 b=Body(m['key'],(d[k+'fr'].astype(float)-1.)/24)
 def qmatrix(q):return Rotation.from_quat(q.reshape(-1,4)[:,[1,2,3,0]]).as_matrix().reshape(q.shape[:-1]+(3,3))
 b.world=qmatrix(d[k+'root'])
 q=qmatrix(d[k+'local'])
 for i0,prev in enumerate(b.parents):b.Q[:,i0]=(b.Q[:,prev]@q[:,i0] if prev>=0 else q[:,i0])
 b.p[:]=d[k+'loc']
 return b
def enact(name,t):
 if name in secondary:return reload_pose('action',secondary[name][0])
 if name.startswith('dive'):
  b=dive(Body('bm00',t),random.Random(844),1,16.44)
 elif name.startswith('north'):b=ride(Body('bm09',t),random.Random(101),1,30.048,hands=1)
 elif name.startswith('warm'):b=ride(Body('bm04',t),random.Random(105),5,47.108,hands=2)
 elif name=='stroke':b=reload_pose('longpool',20)
 return b
def tank_spec(name):
 if name in secondary:
  i,center,az,t,duration=secondary[name]
  area=((-1.61,3.604,1.796,1.52,1.662) if i<7 else (-1.349,4.719,1.861,1.372,1.789))
  return center,az,area,t-.084,duration
 if name=='stroke':return (14.243,54.819),pi,(-3.915,4.711,3.712,1.171,1.151),18.108,6.21
 # clip origin (XY), orientation, domain, start, duration.
 if name.startswith('dive'):return (15.25,42.716),pi,(-1.84,4.26,2.02,1.81,2.02),17.226,2.48
 if name.startswith('north'):return (11.735,72.65),-pi/2,(-1.91,5.062,2.249,1.63,2.29),30.119,2.15
 if name.startswith('warm'):return (32.032,64.01),0.,(-1.923,5.094,2.466,1.421,2.234),47.184,2.127
def prepare(name,duration=None):
 origin,angle,area,tstart,dur=tank_spec(name)
 if duration:dur=duration
 start=int(tstart*24)-1;end=start+math.ceil(dur*24)
 if name.startswith('dive'):ts=event_times(16.44)
 else:ts=ride_times(30.048 if name.startswith('north') else 47.108)
 b=enact(name,ts)
 caps=body_proxy(b,origin,angle)
 collider=CubicSpline(b.t,caps)
 return collider,dict(origin=origin,angle=angle,area=area,start=start,end=end)
def preview(surf,foam,zero,dx):
 # Two orthogonal diagnostic projections with the whitewater concentration in the highlights.
 rho=surf[...,0]
 vel=surf[...,1:]/np.maximum(.0001,rho[...,None])
 ss=np.sqrt((vel**2).sum(-1))
 packs=[]
 for axis in [0,1]:
  s0=slice(None) if axis else slice(zero-2,None)
  q=(rho[s0]).max(axis=axis)
  m=np.minimum(1.,(rho[s0]*.069*ss[s0]).max(axis=axis))
  b=foam[s0].max(axis=axis)
  g=np.stack([.214*q+1.03*b+.73*m,.496*q+.68*b,.856*q+.23*b],axis=2)[::-1]
  g+=.073
  im=Image.fromarray(np.uint8(255*g.clip(0,1)))
  packs.append(im.resize((432,round(432*g.shape[0]/g.shape[1])),Image.Resampling.LANCZOS))
 can=Image.new('RGB',(432,sum(a.height for a in packs)))
 can.paste(packs[1],(0,0));can.paste(packs[0],(0,packs[1].height))
 return can
def run(name='dive',dx=.036,sub=14,it=19,npc=4,omega=1.772,alpha=.969,tmax=None,save=False,vmax=12.,dest='test',stride=1):
 tick=time.perf_counter()
 collider,meta=prepare(name,tmax)
 x1,x2,r,bot,top=meta['area']
 xgrid=lambda x:int(math.ceil(x/dx/8.)*8)+8
 nx=xgrid(x2-x1);ny=xgrid(r*2);nz=xgrid(bot+top);sw=int(bot/dx)+4
 x0=x1-dx*3;y0=-ny*dx*.5
 dt=1/(24*sub)
 count=(nx-4)*(ny-4)*(sw-2)*npc
 print(nx,ny,nz,'cells',nx*ny*nz,'tracers',count,'dt',dt,flush=True)
 ensure(sim.create(nx,ny,nz,sw,dx,dt,npc,alpha,x0,y0))
 out=Path('data')/(dest+'_'+name)
 out.mkdir(exist_ok=True,parents=True)
 lo=sw-min(sw-2,round(.91/dx));hi=nz-2
 meta.update(dx=dx,shape=[nx,ny,hi-lo],sw=sw-lo,x0=x0,y0=y0,npc=npc,sub=sub,flip=alpha,particles=count)
 (out/'domain.json').write_text(json.dumps(meta))
 R=np.zeros((hi-lo,ny,nx,4),np.float32)
 S=np.zeros((hi-lo,ny,nx),np.float32)
 if name=='stroke':
  t=meta['start']/24.
  arr=np.ascontiguousarray(np.concatenate([collider(t),collider(t,1)],axis=1),np.float32)
  ensure(sim.trim(arr.ctypes.data,len(arr)))
 idx=0
 frames=range(meta['start'],meta['end']+1)
 for f in frames:
  # collider samples at staggered half steps
  if f>meta['start']:
   for j in range(sub):
    t=(f-1)/24.+dt*(j+.5)
    b=collider(t);v=collider(t,1)
    arr=np.ascontiguousarray(np.concatenate([b,v],axis=1),np.float32)
    ensure(sim.step(arr.ctypes.data,len(arr),it,omega,vmax))
  if f%stride:continue
  ensure(sim.extract(lo,hi,R.ctypes.data,S.ctypes.data))
  zero=sw-lo
  rho=R[...,0]
  if not np.isfinite(R.max()):raise ValueError('unstable')
  if save:
   # Store the narrow liquid-air band and moving components only.
   # Crop empty layers. Component 0 is density in liquid rest-density units.
   hi1=np.max(np.where(rho.max(axis=(1,2))>.00008)[0])+2
   region=R[:hi1]
   v=region[...,1:]/np.maximum(region[...,0,None],.0002)
   vv=np.int8(np.round((v*11.).clip(-127,127)))
   r8=np.uint8(np.round((136.*region[...,0]).clip(0,255)))
   m8=np.uint8(np.round((189.*S[:hi1]).clip(0,255)))
   # lz4 or gzip to save network transfers
   import zlib
   data=np.concatenate([r8[...,None],m8[...,None],vv.view(np.uint8)],axis=3)
   packed=zlib.compress(np.ascontiguousarray(data.transpose(3,0,1,2)).tobytes(),1)
   (out/('%04d.v'%f)).write_bytes(packed)
  if idx%2==0 or not save:
   preview(R,S,zero,dx).save(out/('%04d.jpg'%f),quality=92)
  idx+=1
  peak=np.nonzero(rho.max(axis=(1,2))>.11)[0][-1]
  foam=S.sum()*dx**3*1000
  print(f,'%6.2f s'%(time.perf_counter()-tick),'spray %.2f'%((peak-zero+1)*dx),'rho %.2f'%rho.max(),'foam %.3f'%foam,flush=True)
 ensure(sim.closeTank())
if __name__=='__main__':
 a=argparse.ArgumentParser()
 for k,v in [('name','dive'),('dx',.033),('sub',12),('it',18),('npc',4),('alpha',.969),('omega',1.776),('vmax',12.),('dest','test'),('stride',1)]:
  a.add_argument('--'+k,type=type(v),default=v)
 a.add_argument('--tmax',type=float,default=None)
 a.add_argument('--save',action='store_true')
 run(**vars(a.parse_args()))
