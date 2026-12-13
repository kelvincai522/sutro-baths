from motion import *
from deckwork import floor_xy
import copy
@lru_cache(None)
def revised(k):
 m=copy.copy(mesh(k));d=load('staged%d'%k)
 m.matrix=d.matrix;m.joints=d.joints
 m.v=np.memmap(sw/('staged%d.bin'%k),mode='r',dtype='f',shape=m.v.shape)
 return m
@lru_cache(None)
def skirt(k):
 h=copy.copy(dress(k));h.m=revised(k);h.v=h.m.v[:,h.reps].astype(float)
 return h
def report(k):
 m=revised(k);h=skirt(k);b=mesh(k);p=candidate(k,legs=True)
 outer=(time<=145.)|(time>=214.)
 print(k,'outer',np.array_equal(m.v[outer],b.v[outer]),np.array_equal(m.matrix[outer],b.matrix[outer]),np.array_equal(m.joints[outer],b.joints[outer]))
 active=(time>=149.)&(time<=209.25)
 low=[]
 for j in [12,19]:
  foot=p.p.audit['foot '+str(j)]
  w=world(m,m.v[:,foot.ids])
  gap=(w[:,:,2]-floor_xy(w,k))*1.e3
  low.append(gap.min(1))
  speeds=length(np.diff(w[:,:,:2],axis=0))*4.e3
  actual=speeds[(active[1:,None]&(gap[1:]<.55)&(gap[:-1]<.55))]
  print('foot',j,'slip mm/f',np.round(np.percentile(actual,[50,95,99,100]),3))
  intervals=np.flatnonzero(active)
  joint=world(m,m.joints[:,j])
  vel=np.diff(joint[intervals],axis=0)*96.
  acc=np.diff(vel,axis=0)*96.
  print('peak swing',np.round(np.percentile(length(vel),[95,100]),3),'acc',np.round(np.percentile(length(acc),[95,100]),2))
 both=np.minimum(*low)[active]
 print('both gap mm',np.round(np.percentile(both,[0,50,99,100]),3))
 print('model err',length(m.joints[active]-p.P[active]).max()*1.e3,'mm')
 tri=colliders(k)['pants']
 for s in [1,-1]:
  arm=arm_data(m,s);rows=[]
  for i in np.flatnonzero(active)[::2]:
   v=m.v[i].astype(float);vv=h.v[i]
   d,c,jx=near(v[arm.palm],v[tri]);sd,cc,sx=signed(vv,h.tri,v[arm.palm])
   rows.append([time[i],d.min(),sd.min(),len(collision(v[tri],v[arm.tri]))])
  r=np.array(rows)
  print('arm',s,'min pant mm',round(r[:,1].min()*1.e3,2),'hits',int(r[:,3].sum()),'garment range',np.round(np.percentile(r[:,2],[0,50,100])*1.e3,2))
if __name__=='__main__':
 for k in pair:report(k)
