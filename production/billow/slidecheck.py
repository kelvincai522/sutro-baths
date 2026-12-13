import sys;from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from riderweight import *
def distances(q):
 x=abs(q[...,0]-X0);u=Y0-q[...,1];z=q[...,2]
 surf,grad=plate(u)
 d=1./np.sqrt(1.+grad*grad)
 h=(z-surf)*d
 def distline(tx,ty,r):return np.hypot(x-tx,h-d*ty)-r
 def distbox(tx,ty,rx,ry):return np.maximum(np.abs(x-tx)-rx,np.abs(h-d*ty)-ry)
 t=np.minimum(distline(.984*.526,.149,.031),distline(.984*.485,.036,.025))
 t=np.minimum(t,distbox(.984*.528,.012,.050,.136))
 t=np.minimum(t,distbox(.984*.6,.012,.018,.049))
 t=np.minimum(t,np.maximum(x-.492,h-d*camber(x)))
 return np.where((u<0.)|(u>L+.08),1.,t)
if __name__=='__main__':
 for name in ('resting','checking'):
  f=np.load('billow/'+name+'.npz');v=f['v'][:,f['hand']];s=distances(v)
  j=s.argmin(axis=1)
  p=v[np.arange(len(j)),j];t=f['t'];print(name)
  print(" ".join("%g/%+.0f/%+.0f"%(t[i],1000*s[i].min(),(p[i,0]-X0)*1000) for i in range(0,len(t),2) if s[i].min()<.022))
