"""Western gulls, west wind. Distance and clearance checks in camera coordinates."""
import numpy as np
T=2*np.pi
# Individual glide/beat behaviour, scale and phrase.
flock=[
 (1.011,.579,3.08,[(1.29,2.29),(4.148,5.12),(6.59,7.82),(10.56,11.492)]),
 (.947,3.066,3.276,[(.367,1.872),(3.158,4.12),(6.734,8.11),(11.682,13.)]),
 (.974,1.348,3.19,[(2.491,3.846),(7.078,8.17),(9.451,10.79)]),
 (1.067,5.833,2.914,[(1.648,3.07),(5.39,6.872),(8.07,9.18),(11.716,13.17)]),
 (.913,2.233,3.33,[(1.39,2.037),(3.972,5.261),(7.23,8.528),(10.175,11.01)])]
def xyz(i,t):
 phi=flock[i][1]
 if i<2:
  # A pair coasting southwest towards the mast. The trailing bird peels
  # seaward overtaking the bird in front as it climbs through the updraft.
  q=t-.85*i
  x=-23.84-6.182*q+2.586*np.sin(.982*q+phi)-i*4.33
  y=15.76-9.83*q+.826*np.sin(1.342*q+phi)
  z=17.838+i*2.691+.981*np.sin(1.718*q+phi)-.213*np.sin(3.18*q-phi)+1.936*np.tanh((q-4.26)*.71)
 else:
  # Down the line of the breaker; approach from seaward of the camera
  # and lift as the water rolls out of the channel at the north wall.
  q=t-8.65-(i-2)*.594
  x=-50.87+11.22*q+1.366*np.sin(1.192*q+phi)
  y=18.61+6.16*q+(i-2)*3.762+2.486*np.sin(.971*q+phi)
  z=4.881+(i-2)*.971+.731*np.sin(1.837*q+phi)+.242*np.cos(3.12*q-phi)+2.72*(1.+np.tanh((q-2.12)*1.164))
 return np.column_stack([x,y,z])
def smooth(s):
 a=s.clip(0.,1.)
 return a*a*(3.-2.*a)
def flight(i,frames):
 t=(np.asarray(frames,dtype='d')-1.)/24.
 scale,phi,hz,bursts=flock[i]
 phase=T*(hz*t+.0467*np.sin(t*2.768+phi))+.871*phi
 beat=np.zeros_like(t)
 for a,b in bursts:
  beat+=smooth((t-a)/.237)*smooth((b-t)/.259)
 speed=.01
 p=xyz(i,t)
 prev=xyz(i,t-speed);after=xyz(i,t+speed)
 vel=(after-prev)/(speed*2.)
 acc=(prev+after-2.*p)/speed**2
 # Onshore breeze. Roll needed to generate centripetal acceleration.
 rel=vel.copy()
 rel[:,0]-=3.17+.286*np.cos(.97*t+phi)
 rel[:,1]-=.946+.21*np.sin(.462*t-phi)
 air=np.linalg.norm(rel[:,:2],axis=1)
 turn=np.unwrap(np.arctan2(rel[:,0],-rel[:,1]))
 side=(rel[:,0]*acc[:,1]-rel[:,1]*acc[:,0])/air
 bank=np.arctan2(side,9.81+acc[:,2])+.03*np.sin(3.487*t+phi)+.038*np.sin(phase-.297)*beat
 pitch=-np.arctan2(vel[:,2],air)-.063-.0341*beat*np.cos(phase-.626)
 # Small reactive movement of the breast during recovery.
 p[:,2]-=.0216*beat*np.cos(phase-.269)
 ang=np.column_stack([pitch,bank,turn])
 return p,ang,air,phase,beat
if __name__=='__main__':
 from projected import camvec,camera
 ref=np.arange(1.,288.1,.5)
 paths=[]
 for i,g in enumerate(flock):
  p,a,sp,ph,b=flight(i,ref)
  q=np.array([camvec(f,3840) for f in ref])
  rel=p-q[:,:3]; yaw=np.radians(q[:,3])
  d=rel[:,0]*np.sin(yaw)+rel[:,1]*np.cos(yaw)
  uv=np.array([camera(x,y[None,:])[0] for x,y in zip(q,p)])
  vis=(d>.1)&(uv[:,0]>0)&(uv[:,0]<3840)&(uv[:,1]>0)&(uv[:,1]<2160)
  print(i,'speed',round(sp.min(),2),round(sp.max(),2),'ms; visible',ref[vis][[0,-1]],'min z',round(p[:,2].min(),2),'m; nearest',round(d[vis].min(),1),'m')
  apparent=1.392*g[0]*q[:,6]/np.maximum(d,.001)
  for f in range(0,len(ref),32):
   if vis[f]:print(int(ref[f]),*uv[f].round().astype(int),round(apparent[f]),'px max',round(np.degrees(a[f,1])), 'deg')
  for j,u in enumerate(paths):
   print('space',j,round(np.linalg.norm(p-u,axis=1).min(),2))
  paths.append(p)
