import sys
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
import newreach as sw
d=dict(np.load(sw.BASE/'poses.npz'))
f,sk,p,r,q=[d[key] for key in ('f','sk','pos','root','rot')]
changed=sw.movement(**d)
orig=sw.marks(sk,p,r,q)
new=sw.marks(sk,*changed)
print('Errors',*(abs(old[[0,-1]]-nov[[0,-1]]).max() for old,nov in zip(orig,new)))
sample=np.load('geometry/perf/longpool_touch.npz')['p'][30][(f.astype(int)-1)[f%1==0]]
print('touch old v. actual max delta',np.max(abs(orig[0][f%1==0]-sample),axis=(0,2)).round(3))
for name,groups in [('old',orig),('new',new)]:
 a=groups[0]
 speed=24*np.linalg.norm(np.diff(a,axis=0),axis=2)/np.diff(f)[:,None]
 print(name,'max speeds',speed.max(0).round(2),'at',f[speed.argmax(0)])
 print('peak mouth L/R Elbow hand, feet',a[:,[2,5,6,7,8,11,12],2].max(0).round(3))
 direction=-groups[2][:,5,:,1]
 azimuth=np.rad2deg(np.arctan2(direction[:,0],direction[:,1]))
 if name=='old':continue
 print(' f, front azimuth, lip elbow_L elbow_R palm_L palm_R toes_L toes_R')
 for i in np.flatnonzero(f%3==0):
  print(int(f[i]),int(azimuth[i]), np.rint(100*a[i,[2,5,6,7,8,11,12],2]).astype(int))
np.savez(sw.BASE/'motion.npz',f=f,p=new[0],original=orig[0])
