"""Body-conformal coordinates for a film on the curved brass.
World coordinates are in metres. +s reaches zero at the exit.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import numpy as np,sys
from scipy.ndimage import gaussian_filter
from scipy.interpolate import CubicSpline
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from alongbrass import Incline,ease
RUN=int(os.environ['SUTRO_RUN'])
OFFSET,PERSON,TITLE={5:(409,83,'Warm plunge'),3:(608,449,'Western plunge')}[RUN]
plate=Incline(RUN)
assert abs(plate.exit-OFFSET-722.)<1.2
EDGE=plate.total
RATE=24
A=665
B=731
LOC=np.arange(A,B+.24,.25)
BASE=plate.origin
S=plate.arc-EDGE
Y_AXIS=np.array([0.,1.,0.])
def profile(s):
 x=np.interp(s,S,plate.x)+np.maximum(s,0.)
 z=np.interp(s,S,plate.z)
 a=np.interp(s,S,plate.angle)
 return x,z,np.cos(a),np.sin(a)
def point(s,y,z):
 x0,z0,C,D=profile(s)
 x=x0-D*z
 return plate.project(np.stack(np.broadcast_arrays(x,y,z0+C*z),-1))
def flatten(p):
 """Nearest-point projection onto the arc. Keep free stream coordinates downstream."""
 q=(p-BASE)@plate.rotation.T
 u,v,w=np.moveaxis(q,-1,0)
 s=np.interp(u,plate.x,S)+(u-plate.length).clip(0.)+u.clip(max=0.)
 for i in range(6):
  x,z,C,D=profile(s)
  ds=C*(u-x)+D*(w-z)
  s=np.maximum(s+ds,-EDGE)
 x,z,C,D=profile(s)
 h=C*(w-z)-D*(u-x)
 return np.stack((s,v,h),axis=-1)
def case(label,n=1072,m=118):
 p=HERE/'cache'/label
 p.mkdir(parents=True,exist_ok=True)
 x0=.115-EDGE
 w=plate.edge-.0020
 dx=-x0/n;dy=2*w/m
 x=x0+dx*(np.arange(n)+.5)
 y=-w+dy*(np.arange(m)+.5)
 u,z,C,D=profile(x)
 # The real slope is sampled in 62 transverse spans. Give their seams
 # the same heights as the photographic mesh where clearance matters.
 sag=(np.interp(u,plate.panel[:,0],plate.panel[:,1])-z)*C
 bend=np.gradient(np.interp(x,S,plate.angle),dx)
 # Average the two abrupt slope changes over 3 cm in the pressure model.
 bend=gaussian_filter(bend,.030/dx)
 # Crossfall around the folded edges of the metal trough.
 cf=.011*np.minimum(abs(y)/(.478*plate.span),1.)+.0023*ease(abs(y),.344,.374)
 # C,D,kappa and the height of the plate under each column
 np.stack((C,D,bend,sag),-1).astype('f').tofile(p/'arc.bin')
 cf.astype('f').tofile(p/'pan.bin')
 np.savez(p/'bed.npz',C=C,D=D,bend=bend,sag=sag,cf=cf,x=x,y=y)
 return p,x,y,dx,dy,sag,cf
def stub(p,x,y,dx,dy,sag,cf):
 # A synthetic pressure load for time step and convergence trials only.
 width=round(1.38/dx)
 start=np.interp(LOC+OFFSET,plate.f,plate.s)-EDGE
 offset=np.interp(LOC+OFFSET,plate.f,plate.y)
 speed=np.gradient(start,.25)*24.
 poses=np.column_stack((start,offset,speed,np.gradient(offset,.25)*24.))
 s=-.42+np.arange(width)*dx
 grid=np.empty((len(start),width,len(y)),'f')
 for k,t in enumerate(LOC):
  q=s[:,None]
  u=y[None,:]-offset[k]
  level=.0083+.334*abs(u)**1.84+np.square(u/.173)**2*.071+1.726*(q+.051)**2
  leg=.0167+.677*(q-.288)**2+.126*((abs(u)-.081)/.131)**2
  layer=np.minimum(level,leg)
  layer+=.2*(1.-ease(t,692.,699.))
  ground=np.interp(start[k]+s,x,sag)[:,None]+cf[None,:]
  grid[k]=np.clip(layer-ground,.000358,.119)
 export(p,poses,grid,dx,dy)
def export(p,poses,grid,dx,dy):
 assert np.isfinite(poses).all() and np.isfinite(grid).all()
 assert len(poses)==len(LOC)==len(grid)
 print('Lid fields',poses.shape,grid.shape,'min mm',round(1000.*float(grid.min()),3))
 poses.astype('f').tofile(p/'trajectory.bin')
 grid.astype('f').tofile(p/'clearance.bin')
 np.savez(p/'lid.npz',poses=poses,t=LOC,h=grid,dx=dx,dy=dy)
 n=len(np.load(p/'bed.npz')['x']);m=grid.shape[2]
 (p/'case.txt').write_text('%d %d %d %d %.12f %.12f\n'%(n,m,len(LOC),grid.shape[1],dx,dy))
if __name__=='__main__':
 p=case(sys.argv[1],*map(int,sys.argv[2:]))
 stub(*p)
 print(p[0])
