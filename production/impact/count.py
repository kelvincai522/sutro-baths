import numpy as np
from pathlib import Path
p=Path('geometry/spray/detail_dive')
sp=np.load(p/'spray.npy')
x,y,z,u,v,w,r,release,drag=sp.T
print(sp.shape,np.round([sp.min(0),sp.max(0)],3))
for f in range(414,456):
 age=(f-1)/24.-release
 k=(age>=-.004)&(age<1.27)
 dt=(1.-np.exp(-drag*age))/drag
 zz=z+w*dt-9.81/drag*(age-dt)
 k&=(zz>-.041)&(zz<2.691)
 ear=np.abs(age)<1/48.
 if not sum(k):continue
 hi=k&(zz>.23)
 print(f,'%d emitted, %d in flight, %d above .23'% (sum(ear),sum(k),sum(hi)),
   'z %.2f/%.2f'%tuple(np.quantile(zz[k],[.97,1.])),
   'age %.2f'%np.median(age[k]),'vmean %.2f'%w[k].mean(),
   'source',np.around(np.median(sp[k,:3],0),2))
