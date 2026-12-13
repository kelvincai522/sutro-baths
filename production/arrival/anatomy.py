import sys
sys.dont_write_bytecode=True
import numpy as np
from stage import Study,_norm,_unit,_dot,_mv,proj
from digits import hands,body,description
from scipy.spatial.transform import Rotation

def angle(u,v):
 return np.rad2deg(np.arccos(np.clip(_dot(_unit(u),_unit(v)),-1.,1.)))
def angles(d):
 x,y,z=np.moveaxis(d,-1,0)
 return np.rad2deg(np.stack((np.arctan2(x,-y),np.arctan2(z,np.hypot(x,y))),-1))
def ptr(v):return np.array2string(np.array(v),precision=2,floatmode='fixed',suppress_small=True)
def audit(tag,k):
 a=Study(tag,k)
 b=body(k)
 print('Actor',k,*a.names)
 print('mats',b.data['materials'])
 print('wrist and shoulder span local',np.linalg.norm(np.diff(a.sk[[7,8,9],0],axis=0),axis=1))
 for j in (9,16):
  h=hands(b,j)
  print('wrist',j,'bind diff',np.max(abs(a.v[h.ids]-b.data['v'][h.ids])))
  if hasattr(a,'pre'):
   print('shape',_norm(a.pre[0,h.ids]-a.v[h.ids]).max())
   description(h,(a.pre[0,h.ids]-h.center)@h.U*1000)
 F=np.arange(145,192,5) if k==485 else np.arange(145,215,5)
 for f in F:
  i=a.index(f)
  loc=a.root[i];j=a.skel[i];W=a.wskel[i];d=a.D[i]
  print(f,'root',loc[:3,3].round(3),'yaw',angles(-loc[:3,1]).round(1),'chest',angles(-d[3,:3,1]).round(1),'head',angles(-d[5,:3,1]).round(1),'eye',angles(-d[23,:3,1]).round(1))
  if f not in (145,155,170,180,190,195,200,205):continue
  for e in (9,16):
   H=a.bind['sk'][e]
   fingers=a.posed[i,a.w[:,e]>.915]
   print(' ',e,'wrist',W[e].round(3),'fingers',fingers.mean(0).round(3),'arm local',j[e].round(3),'angles',round(float(angle(W[e]-W[e-1],W[e-1]-W[e-2])),1),round(float(angle(W[e]-W[e-1],d[e,:3,:3]@(H[1]-H[0]))),1))
   if f in (145,190):
    print('   shoulder,elbow',W[[e-2,e-1]].round(3).ravel())
 if k==601:
  v,t,col=a.fixed('rail')
  q=np.ptp(v[t,0],axis=1)
  cross=v[t[q>4.],1:]
  print('rail',np.unique(cross.reshape(-1,2),axis=0).round(6))
  p=a.posed[:,a.w[:,9]>.9]
  for j in (9,16):
   points=a.posed[:,a.w[:,j]>.9]
   print(j,'hand bounds',points.min((0,1)),points.max((0,1)))
 return a
if __name__=='__main__':
 for k in (485,601):audit(sys.argv[1] if len(sys.argv)>1 else 'base',k)
