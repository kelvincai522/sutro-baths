from station import *
from boulders import *
def camvec(f,w=1728):
 t=(f-1)/287.
 p=[-30.89-42.13*t+22.97*t**2,-87.71+68.42*t+11.863*t**2,21.36-17.39*t+6.14*t*t]
 p+=np.array([.028*np.sin(10.8*t+2.4)+.0061*np.sin(25.87*t),.019*np.cos(9.46*t)+.0038*np.sin(23.559*t),.038*np.sin(11.43*t-1.75)+.0096*np.cos(18.77*t)])
 yaw=1.56+8.44*t+53.46*t*t-17.19*t**3+.094*np.sin(8.5*t)
 pitch=-4.64-8.28*t+7.59*t*t-.23*np.sin(5.41*t)+.041*np.cos(16.45*t)
 roll=.114-.67*np.sin(3.79*t)+.039*np.sin(20.94*t)
 lens=(18.91+3.819*t*t*(3.-2.*t))*w/36.
 return np.array([*p,yaw,pitch,roll,lens,w*.5,w*.28125])
def plates():
 a=np.load(P/'walls.npz')
 for i,(k,v,sc,r) in enumerate(zip(a['index'],a['v'],a['scale'],a['r'])):
  name=a['names'][k]
  q=np.load(P/(name+'.npz'))
  xyz=(q['v']*sc)@Rotation.from_euler('xyz',r).as_matrix().T+v
  yield i,name,q,xyz,v,r
if __name__=='__main__':
 for i,name,q,p,v,r in plates():
  f=277 if v[1]>0 else 1
  x=camera(camvec(f),p)
  print('%2d'%i,name[:2]+name[-6:],v.round(1),' f',f,' px',x.min(0).round(0),x.max(0).round(0),'peak',x[x[:,1].argmin()].round(0))
