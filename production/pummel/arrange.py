import sys,numpy as np
sys.path.insert(0,'.')
from slowpull import *
from swanfall import pose,mass
def motion(z):
 f,sk,loc,rootq,local,angle,p=z.values()
 u,h=pose(sk,local)
 M=matrix(rootq)
 a=Y(np.rad2deg(angle))
 H=M[:,None]@h
 Q=loc[:,None]+move(M[:,None],u)
 T=move(inverse(a)[:,None],Q-p)
 tops=xyz(np.full(2,-.117),[-.304,.304],np.array([2.722,2.784])-7.193-.285)
 return f,sk,Q,H,T,tops
if __name__=='__main__':
 z=dict(np.load('pummel/'+sys.argv[1]+'.npz'))
 f,sk,Q,H,T,tops=motion(z)
 for m in [1,2,3,4,5,6,7,8,9,10,11,12]:
  print(m,np.round(sk[m,0]*1e3).astype(int),round(np.linalg.norm(sk[m,1]-sk[m,0])*1000,1))
 for k in [540,548,557,568,574,578,584,590,593,594,595,596,597,598,599,600,602,604,605,606]:
  i=np.argmin(abs(f-k))
  wrist=T[i,[9,16]]-tops
  sh=T[i,[7,14]]
  el=T[i,[8,15]]
  foot=T[i,[12,19]]
  print(k,'wr',np.round(wrist.ravel()*1000).astype(int),'reach',np.linalg.norm(tops-sh,axis=-1).round(3),'hip',np.round(T[i,0],3),'el',el[0].round(3),'feet',np.round(Q[i,[12,19],2],3))
