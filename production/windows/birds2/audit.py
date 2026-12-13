from variants import *
from scipy.interpolate import CubicSpline
import resource
scenes=[]
for i in range(5):
 sc=Trial('westwind');s=w.track(i);sc.apply(i,s)
 sc.ideal=CubicSpline(s.f,sc.vals,axis=0)
 sc.ts=CubicSpline(s.f,np.column_stack([s.angles,s.xyz]),axis=0)
 sc.stats=[];sc.uv=[];sc.xyz=[]
 scenes.append(sc)
positions=np.arange(1.,289.,1.)
samples=(positions[:,None]+.1235*np.array([-1.,-.5,0.,.5,1.])).ravel()
bbox=[]
gaps=[]
def projected(pts,cam):
 q=(pts-cam['eye'])@cam['mat']
 return q[:,:2]*np.array([-1.,1.])/q[:,2:3]*cam['lens']*(3840./36.)+[1920.,1080.]
for f in samples:
 raw=Scene.raw(scenes[0],f)
 for i,sc in enumerate(scenes):
  I=(3,4,0,1,2)[i]
  m=raw['model%d'%I]
  if 'body%d'%I not in raw:continue
  vertices=raw['body%d'%I].astype('d')
  expected=sc.raw(f)
  actual=vertices@m[:3,:3].T+m[:3,3]
  mt=expected['model%d'%I]
  predicted=expected['body%d'%I]@mt[:3,:3].T+mt[:3,3]
  X,Y,Z,*origin=sc.ts(f)
  basis=sc.shape+(sc.ideal(f)@sc.basis).reshape((-1,3))
  orient=Rotation.from_euler('yxz',[Y,X,Z]).as_matrix()
  ideal=(sc.s.scale*basis)@orient.T+origin
  em=norm(m[:3,3]-mt[:3,3]); ea=np.max(abs(m[:3,:3]-mt[:3,:3])); ev=norm(predicted-actual).max();ec=norm(ideal-actual).max()
  actual_px=projected(actual,raw)
  lo,hi=actual_px.min(axis=0),actual_px.max(axis=0)
  dep=(raw['eye']-m[:3,3])@raw['mat'][:,2]
  visible=dep>0 and hi[0]>0 and lo[0]<3840 and hi[1]>0 and lo[1]<2160
  if visible:
   er=norm(projected(ideal,raw)-actual_px).max()
   sc.uv.append([f,er,*(hi-lo)])
   if f==round(f):bbox.append((f,i,*lo,*hi))
  sc.stats.append((f,em,ea,ev,ec,norm(actual-m[:3,3]).max()))
  if f==round(f):
   sc.xyz.append(m[:3,3])
   secondary=vertices[0:24*20];assert np.isfinite(secondary).all()
   a=norm(vertices[24*20]-vertices[24*20+12*6])
   b=norm(sc.shape[24*20]-sc.shape[24*20+12*6])
   assert abs(a-b)<.00013,(i,f,a,b)
for i,sc in enumerate(scenes):
 u=np.array(sc.uv)
 vals=np.array(sc.stats)
 sel=(sc.s.f>=1)&(sc.s.f<=288)
 tips=((sc.s.f>=u[:,0].min())&(sc.s.f<=u[:,0].max()))
 print('bird',i+1,'evals',len(vals),'visible min/max',u[[0,-1],0].round(3),'w,h',u[:,2:].max(axis=0).round(2),'max error visual cubic px',round(u[:,1].max(),4))
 print('   max position µm',round(vals[:,1].max()*1e6,2),'rotation err',vals[:,2].max(),'shape mm',round(vals[:,3].max()*1000,4),'max radius (m)',round(vals[:,5].max(),3))
 print('   visible speed',np.round([sc.s.air[tips].min(),sc.s.air[tips].max()],2),'bank °',np.round(np.degrees([sc.s.bank[tips].min(),sc.s.bank[tips].max()]),1),'stroke %',np.round(100*np.mean(sc.s.beat[tips]>.5),2))
 assert u[:,1].max()<.16 and vals[:,3].max()<.0004 and vals[:,1].max()<.0001 and vals[:,2].max()<.0001
for f,*_ in bbox:
 a=np.array([k for k in bbox if k[0]==f])
 for j in range(len(a)):
  for k in range(j):
   v,q=a[j],a[k]
   delta=np.maximum(np.maximum(0.,v[2:4]-q[4:6]),q[2:4]-v[4:6])
   gaps.append((norm(delta),f,int(v[1]),int(q[1])))
print('min gap px',min(gaps))
print('peak MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
