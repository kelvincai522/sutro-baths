"""Driven shallow surface waves with a separate floating aeration and roughness field."""
import numpy as np
import math,time,json,sys
from pathlib import Path
import numba as nb
from PIL import Image
from spec import SLIDES,BOARDS,DIVIDERS,local2world
from scipy.ndimage import gaussian_filter
from concurrent.futures import ThreadPoolExecutor
FOLDER=Path('geometry/waves');FOLDER.mkdir(exist_ok=True)
nx,ny=640,1104
cell=.07364
x0=.042;y0=3.063
step=1/24.
# Joint sample roles are pelvis, heart, mouth, shoulders, elbows, hands, knees, feet.
def readteams(teams):
 data=[]
 for series in teams:
  g=np.load('geometry/perf/'+series+'_touch.npz',allow_pickle=False)
  for i,a in enumerate(g['p']):
   pp=np.float32(a.copy())
   velocity=np.gradient(pp,axis=0)*24.
   kind=g['types'][i]
   influence=np.ones((len(a),len(a[0]),2),np.float32)
   # Attenuate the linear solver in a fully resolved local entry, preserving the longer wave train.
   if series=='featured' or kind in ['rings','rider','jump','diver']:
    strength=(np.hypot(*velocity[:,1,:2].T)+abs(velocity[:,1,2]))
    strength=np.where(strength>2.46,1.,0.)
    primary=np.convolve(strength,np.ones(19),'same').clip(0,1)
    influence[:]*=(1-.72*primary[:,None,None])
   if kind=='overarm' and series=='longpool' and i==20:
    t=np.arange(len(a))/24.
    influence[(t>18.)&(t<24.4)]*=.48
   if kind=='wade':influence*=.78
   data.append(np.concatenate([pp,velocity,influence],axis=2))
 return np.ascontiguousarray(np.stack(data,axis=1).reshape(1441,-1,8),dtype=np.float32)
def domain():
 xx,yy=np.meshgrid(x0+(np.arange(nx)+.5)*cell,y0+(np.arange(ny)+.5)*cell)
 west=(xx>.186)&(xx<22.141)&(yy>3.186)&(yy<83.53)
 south=(xx>20)&(xx<46.809)&(yy>3.18)&(yy<22.165)
 east=(xx>24.594)&(xx<46.826)&(yy>31.34)&(yy<81.179)
 for y in DIVIDERS:east&=(abs(yy-y)>.131)
 ok=west|south|east
 ok[[0,-1],:]=False;ok[:,[0,-1]]=False
 return ok
@nb.njit(cache=True,fastmath=True)
def insert(c,x,y,r,w,sign,impulse,foam,eddy,vx,vy):
 # Each impulse has zero integral in deep water and becomes one-sided at walls.
 X=(x-x0)/cell-.5;Y=(y-y0)/cell-.5
 r=min(.254,max(.072,r))
 reach=(r/cell)*2.21
 for j in range(max(1,int(Y-reach)),min(ny-1,int(Y+reach)+2)):
  v=(j-Y)*cell/r
  for i in range(max(1,int(X-reach)),min(nx-1,int(X+reach)+2)):
   u=(i-X)*cell/r
   d2=u*u+v*v
   if d2>4.91:continue
   f=math.exp(-d2)
   arch=(1.-d2)*f
   c[j,i,0]+=w*f
   c[j,i,1]+=sign*impulse*arch+(u*vx+v*vy)*f
   c[j,i,2]=max(c[j,i,2],foam*math.exp(-.528*d2))
   c[j,i,3]=max(c[j,i,3],eddy*math.exp(-.448*d2))
@nb.njit(cache=True,fastmath=True)
def forcing(c,p,frame,chutes):
 c[:]=0.
 t=frame/24.
 for j in range(len(p)):
  x,y,z,vx,vy,vz,m,n=p[j]
  if z>.761 or z<-.676:continue
  k=j%13
  if k==0:r=.21;w=.053;scale=.212
  elif k==1:r=.243;w=.061;scale=.248
  elif k==2:r=.127;w=.012;scale=.144
  elif k<=4:r=.143;w=.028;scale=.172
  elif k<=6:r=.134;w=.015;scale=.143
  elif k<=8:r=.127;w=.018;scale=.158
  elif k<=10:r=.107;w=.014;scale=.122
  else:r=.09;w=.0135;scale=.119
  depth=math.exp(-(z/scale)**2*.61)
  if depth<.006:continue
  sp=math.sqrt(vx*vx+vy*vy)
  hit=abs(vz)
  strength=min(3.4,sp+hit*.42)
  push=math.tanh(vz*.965)
  front=depth*w*m
  f1=(-push+.264*math.sin(13.78*t+j)+.119*math.sin(22.01*t+j*3.71))*.421*front
  dipole=front*.168
  foam=depth*min(.994,(.174 if k<5 else .116)+.521*hit+.336*sp)*n
  chop=depth*min(1.41,.683+.681*sp+.588*hit)*m
  insert(c,x,y,r,front,1,f1,foam,chop,vx*dipole,vy*dipole)
 for j in range(chutes.shape[0]):
  # Chutes carry a continuous flow down to the receiving pool.
  x,y,ax,ay=chutes[j]
  for i in range(5):
   d=(i-2)*.149
   phase=j*2.61+i*5.87
   gate=math.sin(15.31*t+phase)
   u=.839+.036*math.sin(7.83*t+j*6+i*2.21)+.032*gate
   f=.488+.095*gate+.109*math.sin(9.47*t+phase)+.061*math.cos(15.1*t+j*2.37)
   insert(c,x+u*ax-d*ay,y+u*ay+d*ax,.128,.024*gate,1.,.003112*math.sin(t*12.6+phase),f,.887,.008*ax,.008*ay)
@nb.njit(cache=True,fastmath=True)
def evolve(state,prev,ok,c0,c1):
 # Damped second-order gravity waves. Closed boundaries reflect the normal component.
 courant2=(1.02*step/cell)**2
 for j in range(1,ny-1):
  for i in range(1,nx-1):
   if not ok[j,i]:continue
   ce=prev[j,i]
   h=ce[0];w=ce[1];s=ce[2];a=ce[3]
   lap=0.;foam=0.;stir=0.;drag=1.
   for k in range(4):
    ii=i+(k==0)-(k==1);jj=j+(k==2)-(k==3)
    if ok[jj,ii]:
     adj=prev[jj,ii]
     lap+=adj[0]-h;foam+=adj[2]-s;stir+=adj[3]-a
    else:drag=.747
   r=c1[j,i]
   v=.977*drag*(w+courant2*lap+r[1])
   dh=(r[0]-c0[j,i,0])*.784
   lvl=h+.997*v+.0128*lap+dh
   new=.9981*lvl/(1.+19.*lvl*lvl)
   state[j,i,0]=new
   state[j,i,1]=v
   state[j,i,2]=max(s*.938+.062*foam,r[2])
   state[j,i,3]=max(a*.949+.104*stir,r[3])
@nb.njit(cache=True,fastmath=True)
def encode(atlas,j,i,v):
 for y in range(ny):
  for x in range(nx):
   w=v[y,x]
   # One code step is 0.68 mm. The neutral level is exact.
   q=round(w[0]*1470.588)
   intensity=max(0,min(255,round(w[2]*244)))
   movement=max(0,min(255,round((w[3]+min(.31,abs(w[1])*19.74))*224)))
   atlas[j+y,i+x,0]=min(255,max(0,128+q))
   atlas[j+y,i+x,1]=intensity if intensity>2 else 0
   atlas[j+y,i+x,2]=movement if movement>4 else 0
def export(atlas,id):
 p=FOLDER/('sea%d.png'%id)
 Image.fromarray(atlas[::-1]).save(p,compress_level=4)
def go():
 teams=['longpool','southpool','saline','action','featured','sun','deck']
 if len(sys.argv)>1:teams.extend(sys.argv[1:])
 u=readteams(teams)
 print('motion centres',u.shape,flush=True)
 channels=[(*local2world(q,q[4],0),math.cos(q[3]),math.sin(q[3])) for q in SLIDES]
 channels=np.array(channels,dtype=np.float32)
 F=np.zeros((ny,nx,4),np.float32);G=F.copy();salt=domain()
 previous=F.copy();current=F.copy()
 spec=dict(origin=(x0,y0),angle=0.,dx=cell,x0=0.,y0=0.,shape=[nx,ny,1],cols=11,rows=11)
 (FOLDER/'waves.json').write_text(json.dumps(spec))
 t0=time.perf_counter()
 with ThreadPoolExecutor(2) as pool:
  for f in range(-58,1441):
   forcing(current,u[max(f,0)],f,channels)
   evolve(G,F,salt,previous,current)
   previous,current=current,previous
   F,G=G,F
   if f<0 or f%2:continue
   chunk,off=divmod(f,240)
   if off==0 and chunk:
    encode(atlas,10*ny,10*nx,F)
    pool.submit(export,atlas,chunk-1)
    print('pass',chunk,'time',round(time.perf_counter()-t0,3),'max displacement',np.max(abs(F[...,0])),'mean',np.mean(abs(F[...,0])),'foam',np.mean(F[...,2]),flush=True)
   if f==1440:break
   if off==0:atlas=np.zeros((ny*11,nx*11,3),np.uint8)
   j,i=divmod(off//2,11)
   encode(atlas,j*ny,i*nx,F)
   if f in (128,336,530,608,730,1118):
    pix=np.clip(.5+F[...,0]*10.+(np.gradient(F[...,0])[0])*44,0,1)
    image=np.stack([F[...,2]*.87+pix*.273,.42+pix*.31+F[...,3]*.24,.49+pix*.388],axis=2)
    Image.fromarray(np.uint8((255*image[::-1]).clip(0,255))).save('previews/flow%d.jpg'%f,quality=94)
 print('done',round(time.perf_counter()-t0,3),flush=True)
if __name__=='__main__':go()
