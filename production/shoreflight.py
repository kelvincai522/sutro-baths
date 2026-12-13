"""A group banking into the onshore wind as the camera backs along the warm tanks."""
import numpy as np,math
gulls=[
 # horizontal arc, lag at the window, height, ground speed, phase of slope, scale, wingbeat rate, flapping windows relative to station
 (-5.91,1220,6.86,9.68,.51,1.,3.12,[(-2.89,-1.78),(.1,1.15)]),
 (-8.97,1230,8.48,9.39,1.77,.944,3.26,[(-3.01,-2.04),(-1.67,-.79),(1.14,1.94)]),
 (-13.93,1239,7.56,9.91,4.3,.923,3.16,[(-1.29,-.24),(.38,1.5)]),
 (-7.48,1251,5.16,10.4,2.99,.981,2.98,[(-1.83,-.38),(1.14,2.83)])]
def path(i,fr):
 x0,frame,z0,speed,phi,size,rate,bursts=gulls[i]
 t=(np.atleast_1d(fr).astype('d')-frame)/24.
 wave=2*np.pi*(rate*t+.054*np.sin(t*3.06+phi))+phi
 def smooth(x):
  u=np.clip(x,0.,1.);return u*u*(3.-2.*u)
 beat=np.zeros_like(t)
 for a,b in bursts:beat+=smooth((t-a)/.213)*smooth((b-t)/.232)
 arc=1.618*np.sin(1.37*t+phi)+.348*np.sin(2.42*t+.73*phi)
 x=x0+arc
 y=74.5-speed*t+.25*np.cos(1.41*t+phi)
 # Rising along the wall, then losing a little height as the bird changes heading.
 z=z0+.629*np.sin(1.85*t+phi-.76)+.194*np.cos(2.9*t+phi)+.19*t-.028*beat*np.cos(wave-.236)
 # Body axis points into the airflow. Bank into the lateral acceleration.
 vel_x=2.21666*np.cos(1.37*t+phi)+.842*np.cos(2.42*t+.73*phi)
 vel_y=-speed-.3525*np.sin(1.41*t+phi)
 vel_z=1.164*np.cos(1.85*t+phi-.76)-.5626*np.sin(2.9*t+phi)+.19
 forward_x=vel_x-4.47-.34*np.sin(.47*t+phi)
 forward_y=vel_y-2.7-.17*np.cos(.57*t)
 airspeed=np.hypot(forward_x,forward_y)
 yaw=np.arctan2(forward_x,-forward_y)
 pitch=-np.arctan2(vel_z,airspeed)-.046-.023*np.cos(wave-.529)*beat
 side=-3.037*np.sin(1.37*t+phi)-2.038*np.sin(2.42*t+.73*phi)
 bank=np.arctan2(side,9.81)+.036*np.sin(3.3*t+phi)+.04*np.sin(wave)*beat
 a=np.column_stack([x,y,z]);ang=np.column_stack([yaw,bank,pitch])
 return a,ang,airspeed,wave,beat
def flight(i):
 fr=np.arange(1100,1442,.5)
 y=path(i,fr)[0][:,1]
 # Before entering the field of view, beyond the corner of the hall.
 a=int(fr[np.argmax(y<102.5)])
 b=int(fr[np.argmax(y<33.)])
 return a,b
if __name__=='__main__':
 from frustum import projection
 ref=np.load('geometry/sub8.npy');out=[]
 for i in range(len(gulls)):
  a,b=flight(i);f=np.arange(a,b);v=path(i,f)
  print('Gull',i,a,b,'m/s air',v[2].min().round(2),v[2].max().round(2))
  p=ref[f-1];q=v[0];s=(q-p[:,:3])*(p[:,0]/(p[:,0]-q[:,0]))[:,None]+p[:,:3]
  u,y,z=projection(q,p).T
  visible=(s[:,1]<83.6)&(s[:,2]<12.62)&(u>0)&(u<1)&(y>0)&(y<1)&(z>0)
  print('  first,last visible',f[visible][[0,-1]],'min clearance',round(-q[:,0].max(),3), 'm')
  assert q[:,2].min()>2.8 and not visible[:4].any() and not visible[-7:].any()
  for k in range(0,len(f),8):
   if not visible[k]:continue
   print(f[k],round(u[k]*3840),round(y[k]*2160),'bank',round(v[1][k,1]*57.3),'flap',round(v[4][k],1))
   out.append((int(f[k]),i,float(u[k]*3840),float(y[k]*2160)))
  for j in range(i):
   t0,t1=flight(j);ok=(f>=t0)&(f<t1)
   d=np.linalg.norm(q[ok]-path(j,f[ok])[0],axis=1)
   print('Nearest bird',j,'gap',d.min().round(2),'m')
   assert d.min()>1.72
 import json
 open('coast/where.json','w').write(json.dumps(out))
