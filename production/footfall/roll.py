"""Project computed water onto existing XY footprints. Keep the original
sample schedule so each parcel has only one active shutter interval."""
import sys,numpy as np,json
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1]/'inlet')]
import jets as jet
import threads,reverse
from bubbles import Foam
here=Path(__file__).resolve().parent
root=here.parent
def panels(tag,src,out):
 folder=root/'geometry'/'spray'/f'{src}_{tag}'
 jet.SRC=folder
 c=json.loads((folder/'event.json').read_text())
 begin=c['start']+1;stop=c['end']
 jet.BASE=begin+3
 jet.END=reverse.END=stop
 directory=here/'banks'/out/tag
 directory.mkdir(exist_ok=True,parents=True)
 first=842
 assert tag=='high'
 rng=np.random.default_rng(629144)
 b=jet.source(rng,True)
 # The heaviest water briefly forms rims. Suppress very fine drops at
 # the centre and let each patch have its own breakup distribution.
 b.n[:]=np.maximum(1,np.rint(b.n*rng.uniform(.52,1.03,len(b.n)))).astype('i')
 b.base[:]*=rng.uniform(.792,1.173,len(b.n))
 particles=jet.launches(b,rng)
 particles[2][:]*=np.clip(rng.lognormal(-.107,.304,len(particles[2])),.42,1.488)
 reverse.pulse(particles,folder,directory/'pool.exr')
 air=Foam(root/'data'/f'{sys.argv[4]}_{tag}',tag,c)
 report={}
 for f in range(begin,stop+1):
  file=folder/('skin%04d.npz'%(f-1))
  with np.load(file) as fluid:
   p,u,j,a=[fluid[k] for k in ('p','vel','tri','foam')]
   bubbles=air.emit(fluid['bub'],f)
  if f<first:continue
  drops=np.float32(jet.sample(particles,f))
  cloud=np.concatenate((drops,bubbles))
  if not len(cloud):cloud=np.float32([[0.,0.,-.12,0.,0.,0.,.00001,-1.,791.,-1.]])
  w=np.clip((p[:,2]+.003)/.069,0.,1.)
  if f>first:
   t,v,face,fo,cov=threads.mesh(b,f)
   j=np.concatenate((j,face+len(p)))
   p=np.concatenate((p,t));u=np.concatenate((u,v))
   a=np.r_[a,fo];w=np.r_[w,cov]
   if not len(j):
    p=np.float32([[0,0,-.17],[.001,0,-.17],[0,.001,-.17]])
    u=p*0.;j=np.int32([[0,1,2]]);a=np.zeros(3,'f');w=0.*a
   tail=min(1.,max(0.,(stop+1.-f)*.128))
   if tail<1.:
    p[:,2]=p[:,2]*tail-(1.-tail)*.23
    a*=tail;w*=tail
  assert np.isfinite(p).all() and np.isfinite(u).all() and np.isfinite(cloud).all()
  assert len(w)==len(a)==len(p)
  assert cloud[:,6].min()>0. and cloud[:,6].max()<.015
  area=float(np.pi*np.sum(bubbles[:,6]**2))
  spray=float(np.pi*np.sum(drops[:,6]**2))
  output=dict(p=p,u=u,j=j,air=a,weight=w,grains=cloud)
  np.savez(directory/('%04d.npz'%f),**output)
  report[f]=[len(p),len(j),len(drops),len(bubbles),round(area,6),round(spray,6),int(f>first),1]
  if (f-first)%4==0:print(f,report[f],flush=True)
 print('Subgrid packets',air.run,flush=True)
 (directory/'report.json').write_text(json.dumps(report,indent=1))
if __name__=='__main__':panels(*sys.argv[1:4])
