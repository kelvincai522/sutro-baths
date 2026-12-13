"""Carry air down the sides of the first diver behind the collapsing cavity.

The resolved carrier field stops 91 cm below the free surface. Sample the
incoming air film at the moving skin, follow the submerged body for a finite
retention interval and then damp the inherited velocity toward the velocity of
the surrounding water. All positions are in metres. Expose native subframe
motion samples with the rest of the trajectory.
"""
from pathlib import Path
import json,zlib,math,shutil
import numpy as np
ROOT=Path(__file__).resolve().parent
HERE=ROOT/'impact'/'banks'
BASE=HERE/'pearl'
OUT=HERE/'ribbon'
TANK=ROOT/'data'/'pearl_dive'
FIRST=417
LAST=431

def ramp(x,a,b):
 t=np.clip((x-a)/(b-a),0.,1.)
 return t*t*(3.-2.*t)

def unit(x):
 return x/np.maximum(1.e-10,np.linalg.norm(x,axis=-1,keepdims=True))

def carriers(k,c):
 from scipy.ndimage import map_coordinates
 # A signed velocity voxel is recorded in units of 1/11 m/s.
 raw=zlib.decompress((TANK/('%04d.v'%(k-1))).read_bytes())
 nx,ny,_=c['shape']
 density=np.frombuffer(raw,'B').reshape(5,-1,ny,nx)
 field=density[2:].view('i1')
 base=np.array([c['x0'],c['y0'],-c['dx']*c['sw']])
 def read(p):
  coords=((p-base)/c['dx']-.5).T[::-1]
  sample=lambda x:map_coordinates(x,coords,order=1,output='f',mode='constant',cval=0.)
  d=sample(density[0])/136.
  return np.stack([sample(x) for x in field],axis=1)/11.,ramp(d,.04,.78)
 return read

def release(c):
 from scipy.spatial import cKDTree
 rng=np.random.default_rng(16602127)
 with np.load(ROOT/'cypress'/'solid.npz') as d:
  v=d['p'].astype('d')
  frames=d['f']
 assert np.allclose(np.diff(frames),.25) and abs(c['angle']-np.pi)<1e-7
 v-=np.r_[c['origin'],0.];v[:,:,:2]*=-1.
 early=np.searchsorted(frames,414)
 late=np.searchsorted(frames,425)
 z=v[early:late,:,2]
 ring,ch=np.nonzero((z[:-1]>0)&(z[1:]<=0))
 cut=ring+early
 st=z[ring,ch]/(z[ring,ch]-z[ring+1,ch])
 birth=frames[cut]+.25*st
 # Count each small patch of skin once regardless of mesh tessellation.
 prior=np.c_[np.arange(0,len(ch)),ch]
 sample=v[cut,ch]+st[:,None]*(v[cut+1,ch]-v[cut,ch])
 q=np.c_[sample[:,:2]/.016,birth/.09]
 _,ix=np.unique(np.floor(q).astype('i'),axis=0,return_index=True)
 # Suppress points inside garment openings or the mouth.
 phase=birth[ix]
 x=sample[ix]
 med=cKDTree(np.c_[phase*.21]).query(np.c_[phase*.21],42)[1]
 center=np.median(x[med,:2],axis=1)
 n=(x[:,:2]-center)
 gain=.08+.92*ramp(np.linalg.norm(n,axis=1),.055,.145)
 gain*=.84+.76*ramp(phase,417.15,418.9)*ramp(phase,421.8,420.5)
 gain*=.94-.44*ramp(phase,421.8,423.3)
 # Neighbouring tiny bubbles shed from the same patch in short groups.
 npts=7200
 pick=rng.choice(len(ix),npts,p=gain/gain.sum())
 cluster=np.repeat(pick,rng.integers(2,6,npts))
 n=len(cluster)
 phase=birth[ix[cluster]]+rng.normal(0.,.029,n)
 spot=ch[ix[cluster]]
 drift=v[cut[ix[cluster]]+1,spot]-v[cut[ix[cluster]],spot]
 radial=x[cluster].copy()
 radial[:,:2]-=center[cluster]
 radial=unit(radial-unit(drift)*np.sum(radial*unit(drift),axis=1)[:,None])
 radial+=rng.normal(0,.158,(n,3))
 radial=unit(radial)
 def skin(t):
  loc=(t-frames[0])*4.
  it=np.floor(loc).astype(int)
  u=loc-it
  return v[it,spot]+u[:,None]*(v[it+1,spot]-v[it,spot])
 scale=np.clip(rng.lognormal(np.log(.00246),.48,n),.00048,.0069)
 # Faster slip and a shorter attachment for the largest pockets.
 carry=np.clip(.021+rng.gamma(2.09,.021,n)-scale*1.9,.012,.152)
 depart=phase+24.*carry
 slip=rng.uniform(.003,.023,n)
 speed=np.clip(rng.gamma(4.7,.115,n),.102,1.18)
 rise=np.clip(.064+46.1*scale,.086,.292)
 kick=rng.normal(0.,.18,(n,3))+radial*speed[:,None]
 zero=skin(depart)+radial*slip[:,None]
 push=(skin(depart+.124)-skin(depart-.124))*(24./.248)
 # Turbulent entrainment holds the film in the wake for a fraction of a second.
 initial=push*rng.uniform(.43,.84,(n,1))+kick
 life=np.clip(.17+.23*rng.beta(2.,1.42,n)+carry+.03*rng.normal(size=n),.178,.47)
 ident=1245001+np.arange(n)
 offset=rng.uniform(0.,np.pi*2,n)
 gravity=np.zeros((n,3))
 gravity[:,2]=rise
 drag=np.clip(13.05-774*scale,6.25,13.8)
 p=zero.copy();u=initial.copy()
 print('Crossings',len(ix),'coherent pockets',len(spot),'birth',phase.min(),phase.max(),flush=True)
 for f in range(FIRST,LAST+1):
  carrier=carriers(f,c)
  age=(f-phase)/24.
  mobile=np.flatnonzero((age>carry)&(age<life+.026))
  if len(mobile):
   j=mobile
   dt=np.minimum(age[j]-carry[j],1./24.)[:,None]
   # Extrapolate from the previous exposure, then correct at the midpoint.
   midpoint=p[j]+.5*u[j]*dt
   w,density=carrier(midpoint)
   ambient=.83*density[:,None]*w+gravity[j]
   phi=offset[j]+age[j]*27.6
   ambient+=np.c_[np.sin(phi),np.cos(phi),np.sin(.753*phi)]*.061
   # The current below the stored volume attenuates with the wake.
   rate=drag[j,None]*(.64+.36*density[:,None])
   decay=np.exp(-rate*dt)
   p[j]+=ambient*dt+(u[j]-ambient)*((1.-decay)/rate)
   u[j]=ambient+(u[j]-ambient)*decay
  t=np.full(n,float(f))
  attached=age<=carry
  pts=skin(t)+radial*(slip*ramp(age,0.,carry))[:,None]
  vel=(skin(t+.119)-skin(t-.119))*(24./.238)
  pts[~attached]=p[~attached];vel[~attached]=u[~attached]
  r=scale*ramp(age,-.001,.048)*ramp(life-age,.0,.124)*ramp(pts[:,2],-.046,-.104)
  r*=ramp(f,432.,426.)
  # A smooth fade before a bead could break the local water plane.
  r*=ramp(pts[:,2]+np.abs(vel[:,2])*.18/24.,-.028,-.071)
  active=(r>.000145)&(pts[:,2]>-1.694)
  air=np.float32(np.c_[pts,vel,r,np.full(n,-1.),ident,np.full(n,-1.)][active])
  yield f,air

def build():
 OUT.mkdir(exist_ok=True)
 c=json.loads((TANK/'domain.json').read_text())
 report=json.loads((BASE/'report.json').read_text())
 for src in list(BASE.glob('*.npz'))+[BASE/'pool.exr']:
  if src.suffix=='.npz' and FIRST<=int(src.stem)<=LAST:continue
  if not (OUT/src.name).exists():shutil.copyfile(src,OUT/src.name)
 stats={}
 for f,air in release(c):
  tag='%04d'%f
  src=BASE/(tag+'.npz')
  with np.load(src) as d:
   row={k:d[k] for k in d.files}
  g=row['grains']
  assert np.isfinite(air).all() and (air[:,6]>.0001).all()
  assert np.isin(air[:,8],g[:,8]).sum()==0
  row['grains']=np.concatenate((g,air))
  item=report[str(f)]
  assert item[2]+item[3]==len(g)
  item[3]+=len(air)
  area=np.sum(air[:,6]**2)*math.pi
  litres=np.sum(air[:,6]**3)*math.pi*4./3.*1000.
  item[4]+=round(float(area),6);item[5]+=round(float(area),6)
  stats[f]=[len(air),round(float(area),5),round(float(litres),4),list(np.round(np.percentile(air[:,2],[.1,50,99.9]),3)) if len(air) else []]
  np.savez(OUT/(tag+'.npz'),**row)
  print(f,stats[f],flush=True)
 (OUT/'report.json').write_text(json.dumps(report,indent=1))
 (OUT/'depth.json').write_text(json.dumps(stats,indent=1))
def apply(sc):
 import bpy
 from impact import native as entry
 t=bpy.data.node_groups[entry.MIST]
 for f in range(FIRST,LAST+1):
  z='%04d'%f
  with np.load(OUT/(z+'.npz')) as d:
   obj=sc.objects[entry.SPRAY+z]
   entry.fitDrops(obj,d['grains'],t)
 return verify(sc)
def verify(sc):
 import spindrift as sd
 from impact import native as entry
 count=0;last=None
 for f in range(FIRST,LAST+1):
  z='%04d'%f
  m=sc.objects[entry.SPRAY+z].data
  with np.load(BASE/(z+'.npz')) as old:
   old=old['grains']
  with np.load(OUT/(z+'.npz')) as now:
   air=now['grains'][len(old):]
  a=sd._read(m.vertices)
  assert np.array_equal(a[:len(old)],old[:,:3])
  assert np.array_equal(a[len(old):],air[:,:3])
  assert len(np.unique(air[:,8]))==len(air)
  assert (air[:,2]<-.046).all() and (air[:,7]==-1.).all()
  if last is not None and 420<=f<=430:
   pair,l,r=np.intersect1d(last[:,8],air[:,8],return_indices=True)
   assert len(pair)>.67*min(len(air),len(last))
   speed=np.linalg.norm(air[r,:3]-last[l,:3],axis=1)*24.
   assert np.max(speed)<14.
  last=air
  count+=len(air)
 return count
if __name__=='__main__':build()
