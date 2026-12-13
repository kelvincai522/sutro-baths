from track import *
def deck():
 d=load('deck');tri=d.v[d.tri]
 n=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
 return tri[(n[:,2]>.9999)&(np.abs(tri[:,0,2]-1.23)<.005)]
def measure(k):
 m=mesh(k);f=deck();v=m.v
 low=[]
 for j in (12,19):
  ids=np.flatnonzero((m.w[:,j]>.85)&((m.base[:,2]-m.sk[j,0,2])<-.035))
  w=world(m,v[:,ids])
  states=[]
  for i,t in enumerate(time):
   floor=1.23
   z=w[i,:,2]
   row=np.argmin(z)
   near0=near(w[i,row:row+1],f)
   floor=near0[1][0,2]
   if i>0:vel=(w[i,row,:2]-w[i-1,row,:2])*4.*1000.
   else:vel=np.zeros(2)
   ankle=m.joints[i,j];hip=m.joints[i,j-2]
   slack=(length(m.sk[j-2:j,1]-m.sk[j-2:j,0]).sum()-length(ankle-hip))*1.e3
   states.append([(z[row]-floor)*1.e3,*vel,*ankle*1.e3,slack])
  low.append(np.array(states))
 print('actor',k,'plank tops',len(f),'z',np.round([f[:,:,2].min(),f[:,:,2].max()],5))
 for f0 in np.arange(145.,178.,1.):
  i=I(f0);vert=m.matrix[i,2,3]-1.23
  if f0<146:continue
  print('F%3d'%f0,'hip',int(vert*1.e3),'L',np.round(low[0][i,[0,1,2,6]],1),'R',np.round(low[1][i,[0,1,2,6]],1))
 for c in low:
  y=c[(time>=145.)&(time<=214.)]
  print('minmax',np.round(np.stack([y.min(0),y.max(0)]),2))
if __name__=='__main__':
 for k in pair:measure(k)
