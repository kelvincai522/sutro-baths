import sys
sys.dont_write_bytecode=True
from draw import _unit,_norm,_dot,_x,_y,_z,out,proj,cam
from scipy.spatial.transform import Rotation
import numpy as np
def report(tag):
 src=np.load(out/(tag+'.npz'))
 f=src['frames'];dt=(f[1]-f[0])/24.
 print('\nTime',tag,len(f),'samples at',dt,'s')
 for k in ('142','141'):
  J=src[k+'joint'];R=src[k+'basis']
  bone=src[k+'sk']
  L=src[k+'limb']
  pts=src[k+'reduced']
  ids=src[k+'ids'];w=src[k+'w'][ids]
  def maxs(x):
   i=np.argmax(x)
   return '%.2f@%.2f'%(x[i],f[i])
  def vel(label,x,R=None):
   loc=x
   d=np.diff(loc,axis=0)/dt
   acc=np.diff(d,axis=0)/dt
   avg=np.diff(loc[::4],axis=0)/(4.*dt)
   a1=np.diff(avg,axis=0)/(4.*dt)
   print(k,label,'v',maxs(_norm(d)),'acc',maxs(_norm(acc)),'acc per frame',maxs(_norm(a1)).split('@')[0],end='')
   if R is not None:
    rot=Rotation.from_matrix(R[1:]@np.swapaxes(R[:-1],1,2)).as_rotvec()/dt
    print(' spins',maxs(np.rad2deg(_norm(rot))))
   else:print()
  print(k,'wrist maxima',L[:,0,1].max(),f[L[:,0,1].argmax()],'elbow min/max',L[:,0,0].min(),L[:,0,0].max())
  for name,i in [('Head',5),('Shoulder',7),('Elbow',8),('Wrist',9),('Other shoulder',14),('Other wrist',16)]:vel(name,J[:,i],R[:,i])
  for i in [9,16]:
   tips=pts[:,w[:,i]>.94]
   vel('Hand '+str(i),tips.mean(1))
   speed=_norm(np.diff(tips,axis=0)/dt)
   print('tips',maxs(speed.max(1)))
  if k=='142':
   print('Minimum wrist to rail margin',src[k+'digits'][:,:,3].min(0))
   times=np.where(((f>=953)&(f<=1036))&(f%2==0))[0]
   print('frame, projection thumb and index, left hand, wrist flexion and speed')
   from phalanges import hand
   h=hand()
   tip1=np.searchsorted(ids,h.ids[h.weights[:,0,2]>.84])
   tip2=np.searchsorted(ids,h.ids[h.weights[:,1,2]>.84])
   for i in times:
    q=cam[int(f[i])-1]
    proj0=proj(J[i,9],q)
    digits=np.stack([proj(pts[i,u].mean(0),q)-proj0 for u in (tip1,tip2)])
    print('%4d'%f[i],np.rint(digits[:,:2]).astype(int).ravel(),J[i,9].round(3),round(float(L[i,0,1]),1),round(float(_norm(J[i+1,9]-J[i,9])/dt),2))
if __name__=='__main__':
 for tag in sys.argv[1:]:report(tag)
