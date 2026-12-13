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
 first=726
 assert tag=='north'
 rng=np.random.default_rng(595721)
 b=jet.source(rng,True)
 # The heaviest water briefly forms rims. Suppress very fine drops at
 # the centre and let each patch have its own breakup distribution.
 # Peel drops predominantly off the low, fast sides of the bow.
 # Entrained air is comparatively dim immediately behind the back.
 def step(x,a,b):return jet.ease(x,a,b)
 k=len(b.n)
 x,y,z=b.origin.T
 u,v,w=b.velocity.T
 time=b.time*24.+1.
 kinetic=step(np.hypot(u,v),.413,4.31)
 firstbow=step(time,737.69,729.25)
 rip=step(np.abs(y),.111,.45)
 backwash=step(-u,.62,4.29)*step(x,2.08,.682)
 sides=step(np.abs(v),.66,3.85)*rip
 # Preserve measured velocities and lateral asymmetry. Thin the rear
 # and the highest, most scattered tips on the late splash.
 density=(.65+.47*sides+.187*kinetic+.124*firstbow-.38*backwash)
 b.n[:]=np.maximum(1,np.rint(b.n*density*rng.uniform(.57,1.02,k))).astype('i')
 b.life[:]*=rng.uniform(.931,1.165,k)
 b.velocity[:,2]*=1.-.097*backwash-.121*step(z,.56,1.47)
 b.base[:]*=rng.uniform(.673,1.074,k)
 particles=jet.launches(b,rng)
 particles[2][:]*=np.clip(rng.lognormal(-.097,.281,len(particles[2])),.42,1.488)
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
  w=np.clip((p[:,2]+.003)/.064,0.,1.)
  # Follow the moving rim backwards to pick out the clear portions
  # of the curtain adjacent to the neighbouring, aerated folds.
  x,y,z=p.T
  dx,dy,dz=u.T
  x0=x-.041*dx;y0=y-.04*dy;z0=z-.048*dz
  t=(f-726.)/24.
  A=np.sin(16.4*x0+13.53*y0+6.99*z0-13.9*t)
  B=np.cos(8.751*x0-14.768*y0+24.56*z0+9.32*t+.977*A)
  C=np.sin(31.8*x0+39.292*y0-16.197*z0-11.22*t+.98*B)
  gauze=step(.45*A+.484*B+.27*C,-.63,.78)
  edge=step(z,.018,.35)
  w*=1.-edge*(.041+.248*gauze)
  a*=1.-.27*gauze*edge
  a=np.clip(a,0.,1.)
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
