from probe import *
from ebb import PALM,WINDOW
def ranges(ix,x):
 k=np.nanargmax(x)
 return '%7.2f..%7.2f (%6.2f/%6.2f)'%(x.min(),x.max(),ix[np.argmin(x)],ix[k])
def speed(f,x):
 return np.linalg.norm(np.diff(x,axis=0),axis=-1)*24./np.diff(f).reshape((-1,)+(1,)*(x.ndim-2))
def angular(f,r):
 b=inverse(r[:-1])@r[1:]
 a=np.rad2deg(np.arccos(((np.trace(b,axis1=-2,axis2=-1)-1.)*.5).clip(-1.,1.)))
 return a*24./np.diff(f).reshape((-1,)+(1,)*(a.ndim-1))
def stats(n,dt=.25):
 a=Data(n)
 f=np.arange(1.,121.01,dt)
 use=f<=WINDOW[n][0]
 p,r=a.frames(f,True,True)
 loc,root,q=a.action(f,True,True)
 print('\n',n)
 print('limits thru F',WINDOW[n][0])
 print('Pelvis speeds',ranges(f,speed(f,p[:,0])))
 print('Head speeds',ranges(f,speed(f,p[:,5])))
 print('Head rotations',ranges(f,angular(f,r[:,5])))
 print('Mouth Z',ranges(f,(p[:,5]+move(r[:,5],a.size*np.array([0.,-.124,.013])))[:,2]*100))
 for s,j in ((1,7),(-1,14)):
  notes=a.notes[s]
  print('L' if s==1 else 'R','----')
  for k in ('distance','reach','pronate','flex','dev'):
   print('%11s'%k,ranges(f,notes[k][use]))
  print('elbow °',ranges(f,np.rad2deg(np.arccos((notes['upper']*notes['lower']).sum(1)))[use]))
  palm=r[:,j+2]@PALM[s]
  x=p[:,j+2]+.182*a.size*palm[:,:,0]
  for xx,tag in ((p[:,j],'shoulder'),(p[:,j+1],'elbow'),(p[:,j+2],'wrist'),(x,'tip')):
   print('%11s'%tag,'z',ranges(f,xx[use,2]*100),'m/s',ranges(f,speed(f,xx)))
  for i,label in enumerate(('upper','forearm','hand')):
   print('%11s'%label,'angular',ranges(f,angular(f,r[:,j+i])))
  print('palm down',ranges(f,np.rad2deg(np.arccos(-palm[use,2,2].clip(-1.,1.)))))
  print('toe speed',ranges(f,speed(f,p[:,j+5]+move(r[:,j+5],a.bone[j+5]))))
 for j in range(q.shape[1]):
  d=np.abs((unit(q[:-1,j])*unit(q[1:,j])).sum(1))
  if d.min()<.995:print('local flip',j,d.min(),f[np.argmin(d)])
 print('joint speed peak',np.unravel_index(speed(f,p).argmax(),(len(f)-1,25)),speed(f,p).max())
 for j in (4,5,7,8,9,14,15,16):
  v=angular(f,r[:,j])
  if v.max()>400:print('rot peak F',j,f[v.argmax()],v.max())
if __name__=='__main__':
 for n in IDS:stats(n)
