"""Estimate camera station from a Cliff House photograph in the Western Neighborhoods collection."""
import numpy as np
from scipy.optimize import least_squares
# Image coordinates in the original scan including borders.
def observations(q):
 x,y,z,yaw,pitch,roll,f,u,v,wall,south,north,base,eave,ridge,width=q
 points=[
  (wall,south,eave,520,302,2.1),(wall+width/2,south,ridge,595,271,2.4),
  (wall,south,base,521,384,4.2),(wall,north,eave,425,296,2.7),
  (wall,north,base,424,332,3.6),(-72.1,-19.3,9.67,137,345,8.),
  (-81.,-23.,3.34,80,382,11.),(-74.1,1.4,4.87,176,356,13.),
  (-29.5,-24.6,3.4,368,391,22.),(-65.,138.,14.,325,293,11.),
  (-43.,109.,10.91,363,290,10.),(-109.,212.,7.8,298,301,24.),
 ]
 return np.array(points)
def camera(q,xyz):
 x,y,z,yaw,pitch,roll,f,u,v=q[:9]
 a,b,c=np.radians([yaw,pitch,roll])
 axis=np.array([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b)])
 side=np.array([np.cos(a),-np.sin(a),0.])
 up=np.cross(side,axis)
 right=side*np.cos(c)+up*np.sin(c)
 top=-side*np.sin(c)+up*np.cos(c)
 p=xyz-[x,y,z]
 return np.stack([u+(p@right)*f/(p@axis),v-(p@top)*f/(p@axis)],1)
orig=np.array([-28.,-110.,24.,-6.,-4.,0.,550.,375.,249.,-5.,-35.,60.,5.2,17.15,21.51,23.4])
err=np.array([20.,25.,6.1,11.,9.,1.1,205.,135.,54.,1.5,7.2,2.7,1.1,.91,.84,.69])
def residual(q):
 marks=observations(q)
 im=camera(q,marks[:,:3])
 horizon=camera(q,np.array([[-3500.,10000.,0.],[-.04,10000.,0.]]))
 return np.r_[((im-marks[:,3:5])/marks[:,5,None]).ravel(),(q-orig)/err,(horizon[:,1]-[271,271])/4.]
if __name__=='__main__':
 q=least_squares(residual,orig,max_nfev=150).x
 print('q',q.round(2))
 print(np.c_[observations(q)[:,3:5],camera(q,observations(q)[:,:3])].round(1))
 print('err',np.mean(residual(q)**2))
