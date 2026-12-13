from ledges import *
from scipy.interpolate import LinearNDInterpolator
x,y,z=X.T
use=(x>-42)&(x<42)&(y>86.)&(y<158.)
interp=LinearNDInterpolator(X[use,:2],z[use])
y=np.arange(107,134,.025)
qx=np.arange(-28,29,4)
sample=np.round(interp(qx[:,None],y),2)
for a,k in zip(sample,qx):
 v=np.diff(a)
 print('%3i'%k, ' '.join((('%3.0f'%a[j]) for j in range(0,len(y),80))), '| steep',round(y[v.argmax()],1),round(float(v.max()*40),1))
print(len(X[use]))
