from pathlib import Path
import numpy as np,sys,types
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
sys.modules['boulders']=types.ModuleType('boulders')
from projected import camvec,camera
from westwind import track,FRAMES
import flights
def diagnostic():
 f=FRAMES
 sel=(f>=1)&(f<=288)
 q=np.array([camvec(x,3840) for x in f])
 paths=[];uvs=[];visibles=[]
 for i in range(5):
  s=track(i)
  old=flights.flight(i,f)
  def project(p):
   rel=p-q[:,:3];a,b=np.radians(q[:,3:5].T)
   d=rel[:,0]*np.sin(a)*np.cos(b)+rel[:,1]*np.cos(a)*np.cos(b)+rel[:,2]*np.sin(b)
   uv=np.array([camera(x,y[None,:])[0] for x,y in zip(q,p)])
   vis=sel&(d>.1)&(uv[:,0]>0)&(uv[:,0]<3840)&(uv[:,1]>0)&(uv[:,1]<2160)
   return uv,vis,d
  uv,vis,d=project(s.xyz)
  u0,v0,d0=project(old[0])
  disp=np.linalg.norm(uv-u0,axis=1)
  def rng(x,mask=sel):
   return np.round([x[mask].min(),x[mask].max()],2)
  print('bird',i+1,'eye',rng(f,vis),'original',rng(f,v0),'air',rng(s.air),'in shot',rng(s.air,vis),'bank',rng(np.degrees(s.bank)),'load',rng(s.gload),'climb',rng(s.climb),'depth',rng(d,vis))
  print('proximity',rng(np.linalg.norm(s.xyz[:,:2]-[-72.99,-19.78],axis=-1)),'mast, x',rng(s.xyz[:,0]),'z',rng(s.xyz[:,2]),'screen error',rng(disp,vis))
  print('f    uv   diff px   d metres   air   climb   pitch  bank   beat  rise')
  for j in np.where(vis&((f-1)%8==0))[0]:
   print('%03d %4d %4d  %4d %4d  %5.2f %5.2f %5.2f  %5.1f %5.1f  %5.2f %5.2f'%(f[j],*uv[j],*(uv[j]-u0[j]),d[j],s.air[j],s.climb[j],*np.rad2deg(s.angles[j,:2]),s.amp[j],s.up[j]))
  for k,other in enumerate(paths):
   ds=np.linalg.norm(s.xyz-other,axis=1)
   both=vis&visibles[k]
   if np.any(both):print('with',k+1,'screen sep',rng(np.linalg.norm(uv-uvs[k],axis=1),both),'distance',rng(ds))
   else:print('with',k+1,'distance',rng(ds))
  paths.append(s.xyz);uvs.append(uv);visibles.append(vis)
if __name__=='__main__':diagnostic()
