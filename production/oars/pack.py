"""Measure pressure excess in the arms' moving frame and combine three reaches.
All saved points are in the bath's original metre basis. Velocities are per second.
"""
from pathlib import Path
import sys,json,os,time
import numpy as np
from scipy.ndimage import gaussian_filter
D=Path(__file__).resolve().parent
ROOT=D.parent
sys.path[:0]=[str(D),str(ROOT/'inlet'),str(ROOT)]
from wetarm import Stroke
from whitecaps import Air
import jets as jet,threads,crest,OpenEXR
from jets import ease
RUNS={288:(1,95),293:(1,95),294:(1,95)}
def parcel(src,f,body,tile,special=False):
 p,v,r,d,t,ix,wait=src
 age=(f-1.)/24.-t
 live=np.flatnonzero((age>-.0027)&(age<.643))
 s=age[live]
 pos,u=jet.move(p[live],v[live],d[live],s)
 # Let the base wave lift each grain only at detachment, then follow
 # a ballistic trajectory all the way to its return to the local water.
 if not special:
  pos[:,2]+=body.level(t[live]*24.+1.,p[live])
 z=pos[:,2]-body.level(f,pos)-body.surface(tile,pos)
 size=r[live]*(.42+.58*ease(s,wait[live]*.23,.011+wait[live]))*ease(z,-.003,.012)
 size*=ease(s,.62,.39)
 size*=body.envelope(f,pos)*body.phase(f)
 use=size>.000113
 rows=live[use]
 return np.float32(np.column_stack((pos[use],u[use],size[use],np.maximum(.0,s[use]),rows+(600000 if special else 410000),ix[rows])))
def crop(p,u,j,a,w):
 keep=(w>.011)&(p[:,2]>-.141)
 tris=j[np.any(keep[j],axis=1)]
 seen=np.zeros(len(p),bool)
 seen[tris]=True
 remap=np.cumsum(seen,dtype=np.int32)-1
 return p[seen],u[seen],remap[tris],a[seen],w[seen]
def panels(k,src,bank):
 t0=time.time()
 first,last=RUNS[k]
 src=ROOT/'geometry'/'spray'/f'{src}{k}_stroke'
 directory=D/'banks'/bank/f'bow{k}'
 directory.mkdir(exist_ok=True,parents=True)
 c=json.loads((src/'event.json').read_text())
 rng=np.random.default_rng(2544710+k)
 body=Stroke(k,c,first,last)
 result=body.shedding(rng)
 if result is not None:special,hits=result
 else:special,hits=None,[]
 jet.SRC=src
 jet.BASE=c['start']+4
 jet.END=c['end']
 particles=None
 if len(np.load(src/"spray.npy"))>1:
  b=jet.source(rng,True)
  particles=jet.launches(b,rng)
 air=Air(ROOT/'data'/src.name)
 nx,ny,_=c['shape']
 old=OpenEXR.File(str(src/'interaction.exr')).channels()['RGB'].pixels
 atlas=np.zeros_like(old,dtype='f')
 xx,yy=np.meshgrid(np.arange(nx,dtype='f'),np.arange(ny,dtype='f'))
 X=(xx+.5)*c['dx']+c['x0']
 Y=(yy+.5)*c['dx']+c['y0']
 sites=np.stack((X,Y),axis=-1)
 margin=np.minimum(np.minimum(xx,nx-1-xx),np.minimum(yy,ny-1-yy))*c['dx']
 edge=ease(margin,.053,.271)
 report={}
 for f in range(first-8,last+1):
  file=src/('skin%04d.npz'%(f-1))
  with np.load(file) as fluid:
   p,u,j,a=[fluid[key] for key in ('p','vel','tri','foam')]
   bubbles=air.emit(fluid['bub'][::5],f)
  if f<first:continue
  v,h=divmod(f-1-c['start'],c['cols'])
  loc=np.s_[v*ny:(v+1)*ny,h*nx:(h+1)*nx]
  raw=np.float32(old[::-1][loc])
  phase=body.phase(f)
  wt=np.float32(phase*body.envelope(f,sites)*edge)
  # Preserve the large measured wave. Add only the local impact fronts
  # of the liquid around the hands and the shoulders. Suppress the cavity
  # under the centre of the body to avoid counting displacement twice.
  field=atlas[loc]
  base=raw[:,:,0]
  band=gaussian_filter(base,.039/c['dx'])
  z=np.clip(band*.475+(base-band)*.659,-.033,.048)
  a0=gaussian_filter(raw[:,:,1],.018/c['dx'])*.503
  a1=gaussian_filter(raw[:,:,2],.018/c['dx'])*.437
  # Add low-amplitude remnant ripples from the captured surface crossings.
  for stamp,x,y,speed,entry in hits:
   dt=(f-stamp)/24.
   if dt<0. or dt>.982:continue
   r=np.hypot(X-x,Y-y)
   strength=(.61 if not entry else 1.)*min(1.,.059+.266*speed)
   e=(r-.078-dt*.827)/(.052+.036*dt)
   z+=.0118*strength*np.exp(-2.59*dt)*ease(dt,0.,.085)*(np.exp(-e*e)-.714*np.exp(-(.856*e+1.52)**2))
   a0+=.041*strength*np.exp(-6.84*dt)*np.exp(-.32*e*e)
  field[:,:,0]=z*wt
  field[:,:,1]=a0*wt
  field[:,:,2]=a1*wt
  tile=field[:,:,0]
  droplets=parcel(particles,f,body,tile) if particles is not None else np.empty((0,10),"f")
  if special is not None:
   droplets=np.concatenate([droplets,parcel(special,f,body,tile,True)])
  # Keep air under the local surface. Compress the bubble path close
  # to the boundary so buoyant packets burst against it.
  bubbles[:,6]*=ease(bubbles[:,2],-.358,-.171)*body.envelope(f,bubbles)*phase*ease(bubbles[:,2],.008,-.023)
  bubbles[:,2]+=body.level(f,bubbles[:,:3])+body.surface(tile,bubbles)
  bubbles=bubbles[bubbles[:,6]>.000113]
  if len(bubbles):assert np.max(bubbles[:,2]-body.level(f,bubbles[:,:3])-body.surface(tile,bubbles))<.0081
  cloud=np.concatenate((droplets,bubbles))
  if len(cloud):
   cloud[:,:3]=cloud[:,:3]@body.R.T+body.origin
   cloud[:,3:6]=cloud[:,3:6]@body.R.T
   cloud[:,8]+=k*16384
  # Clip the upper skins by wetness and camera exposure. The frame's
  # field is continuous below the open edge of each thin sheet.
  weight=ease(p[:,2],.005,.054)
  if particles is not None:
   d,t,faces,air0,cov=threads.mesh(b,f)
   j=np.concatenate([j,faces+len(p)])
   p=np.concatenate([p,d]);u=np.concatenate([u,t])
   a=np.r_[a,air0];weight=np.r_[weight,cov]
  local=body.envelope(f,p)*phase
  weight*=local
  rim=body.surface(tile,p)
  # Move the merge edge with the new surface. The tips stretch into
  # air instead of riding with the underlying ripple.
  p[:,2]+=ease(p[:,2],.118,.0)*(rim-body.surface(base,p))*.637
  p[:,2]=body.level(f,p)+local*p[:,2]-(1.-local)*.09
  p,u,j,a,weight=crop(p,u,j,a,weight)
  p=np.float32(p@body.R.T+body.origin)
  u=np.float32(u@body.R.T)
  assert np.all(np.isfinite(p)) and np.all(np.isfinite(u)) and np.all(np.isfinite(cloud))
  if len(cloud):assert cloud[:,6].min()>0. and cloud[:,6].max()<.015
  np.savez(directory/f'{f:04d}.npz',p=p,u=u,j=j,air=np.float32(a*.92),weight=np.float32(weight),grains=cloud)
  report[f]=[len(p),len(j),len(droplets),len(bubbles),round(float(np.pi*np.sum(cloud[:,6]**2)),6),round(float(np.max(abs(tile))),5)]
  if f%12==0 or f in (first,last):print(k,f,report[f],round(time.time()-t0,2),'s',flush=True)
 # Crop empty rows off the pressure grid. Reserve guard frames on both
 # ends so the first and last visible frame never switch at mid exposure.
 count=last-first+3
 cropped=np.zeros((int(np.ceil(count/c['cols']))*ny,c['cols']*nx,3),'f')
 for f in range(first,last+1):
  v,h=divmod(f-1-c['start'],c['cols'])
  i,j=divmod(f-first+1,c['cols'])
  cropped[i*ny:(i+1)*ny,j*nx:(j+1)*nx]=atlas[v*ny:(v+1)*ny,h*nx:(h+1)*nx]
 c.update(start=first-2,end=last,rows=len(cropped)//ny,name=f'Opening scull {k}')
 crest.image(cropped,directory/'interaction.exr')
 (directory/'event.json').write_text(json.dumps(c,indent=1))
 (directory/'report.json').write_text(json.dumps(report,indent=1))
 print('Totals',np.sum(list(report.values()),axis=0),flush=True)
def combine(bank):
 dest=D/'banks'/bank
 report={}
 for f in range(1,96):
  sets={item:[] for item in ('p','u','j','air','weight','grains')}
  count=0
  for k,(a,b) in RUNS.items():
   if not a<=f<=b:continue
   src=dest/f'bow{k}'/f'{f:04d}.npz'
   with np.load(src) as surf:
    for item in sets:sets[item].append(surf[item]+(count if item=='j' else 0))
    count+=len(sets['p'][-1])
  out={key:np.concatenate(rows) for key,rows in sets.items()}
  if not len(out['p']):
   out.update(p=np.float32([[35.,15.,-.148],[35.001,15.,-.148],[35.,15.001,-.148]]),u=np.zeros((3,3),'f'),j=np.int32([[0,1,2]]),air=np.zeros(3,'f'),weight=np.zeros(3,'f'))
  if not len(out['grains']):out['grains']=np.float32([[35.,15.,-.19,0.,0.,0.,.00001,-1.,1781.,-1.]])
  assert out['j'].min()>=0 and out['j'].max()<len(out['p'])
  for name,item in out.items():assert item.dtype in ('float32','int32'),(name,item.dtype)
  np.savez(dest/f'{f:04d}.npz',**out)
  report[f]=[len(out[k]) for k in ('p','j','grains')]
 (dest/'report.json').write_text(json.dumps(report,indent=1))
 print('Total mesh',np.sum(list(report.values()),axis=0),'Peak mesh',np.max(list(report.values()),axis=0),flush=True)
if __name__=='__main__':
 for n in sys.argv[3:]:
  if n=='combine':combine(sys.argv[2])
  else:panels(int(n),sys.argv[1],sys.argv[2])
