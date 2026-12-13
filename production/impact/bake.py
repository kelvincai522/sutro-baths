"""Package the mesh with breakup, air and motion samples."""
import numpy as np,sys,json
from pathlib import Path
import jet,threads,returns
from effervescence import Air
base=Path(__file__).resolve().parent
def make(src='detail',take='gold'):
 jet.SRC=folder=base.parent/'geometry'/'spray'/(src+'_dive')
 directory=base/'banks'/take
 directory.mkdir(parents=True,exist_ok=True)
 rng=np.random.default_rng(72398219)
 b=jet.source(rng,True)
 sp=jet.launches(b,rng)
 returns.pulse(sp,folder,directory/'pool.exr')
 air=Air(base.parent/'data'/(src+'_dive'))
 oldpath=base.parent/'geometry/spray/detail_dive'
 old=np.load(oldpath/'spray.npy')
 report={}
 peakB=0;total=0
 for f in range(413,473):
  name='skin%04d.npz'%(f-1)
  fluid=np.load(folder/name)
  prev=np.load(oldpath/name)
  p,u,faces,foam=[fluid[k] for k in ('p','vel','tri','foam')]
  skin=bool(len(prev['tri']))
  coverage=np.clip((p[:,2]+.002)/.073,0.,1.)
  # Bubble motion spans frames even as the enclosing sheet changes topology.
  drops=np.float32(jet.sample(sp,f))
  bubbles=air.emit(fluid['bub'],f)
  parcels=np.concatenate((drops,bubbles))
  cloud=bool(len(prev['bub']) or ((f-1.)/24.-old[:,7]>=-.004).any())
  first=len(p)
  if skin:
   q,w,j,m,a=threads.mesh(b,f)
   faces=np.concatenate((faces,j+len(p)))
   foam=np.r_[foam,m]
   coverage=np.r_[coverage,a]
   p=np.concatenate((p,q));u=np.concatenate((u,w))
  tail=min(1.,max(0.,(473.-f)*.128))
  if tail<1.:
   p[:,2]=p[:,2]*tail-(1.-tail)*.21
   foam*=tail;coverage*=tail
  # The first exposure of an event may have only a newly emerging crest.
  # Keep a near-zero seed under the water for such a timed datablock.
  if cloud and not len(parcels):
   parcels=np.float32([[0.,0.,-.032,.0,.0,.0,.000003,-1.,781.,-1.]])
  if skin and not len(faces):
   p=np.float32([[0,0,-.098],[.001,0,-.098],[0,.001,-.098]])
   faces=np.int32([[0,1,2]]);u=0*p;foam=np.zeros(3,'f');coverage=0*foam
  assert np.isfinite(p).all() and np.isfinite(u).all() and np.isfinite(parcels).all()
  assert len(foam)==len(coverage)==len(p)
  assert len(faces)==0 or faces.max()<len(p)
  area=float(np.sum(parcels[:,6]**2)*np.pi)
  concentration=float(np.sum(bubbles[:,6]**2)*np.pi)
  report[str(f)]=[len(p),len(faces),len(drops),len(bubbles),round(area,5),round(concentration,5),int(skin),int(cloud)]
  if f%4==0 or (f<420 and (len(p) or cloud)):
   print(f,'%5d + %5d vertices %6d faces %5d drops %5d air areas %.4f %.4f'%(first,len(p)-first,len(faces),len(drops),len(bubbles),area,concentration),skin,cloud,flush=True)
  if not skin and not cloud:continue
  np.savez(directory/('%04d.npz'%f),p=p,u=u,j=faces,air=foam,weight=coverage,grains=parcels)
  peakB=max(peakB,concentration);total+=len(parcels)
 (directory/'report.json').write_text(json.dumps(report,indent=1))
 print('Event',total,'peak bubble projected area',peakB,flush=True)
if __name__=='__main__':make(*sys.argv[1:])
