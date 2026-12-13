from geometry import *
def anthrop(a):
 # Segment approximation. Positions along limb from proximal joint.
 pos=a.pos;end=a.ends
 items=[(.49,pos[:,0]+.46*(pos[:,4]-pos[:,0])),(.08,.5*(pos[:,5]+end[:,5]))]
 for j in [7,14]:
  items.extend([(.029,pos[:,j]+.436*(pos[:,j+1]-pos[:,j])),(.016,pos[:,j+1]+.43*(pos[:,j+2]-pos[:,j+1])),(.006,end[:,j+2]),(.101,pos[:,j+3]+.433*(pos[:,j+4]-pos[:,j+3])),(.047,pos[:,j+4]+.433*(pos[:,j+5]-pos[:,j+4])),(.015,.5*(pos[:,j+5]+end[:,j+5]))])
 return sum(v*w for w,v in items)/sum(w for w,v in items)
def metrics(a):
 center=anthrop(a)
 leg=[];slack=[];p=a.p
 for j in [10,17]:
  u=a.P[:,j+1]-a.P[:,j];v=a.P[:,j+2]-a.P[:,j+1]
  knee=np.rad2deg(np.arccos(np.clip(dot(unit(u),unit(v)),-1.,1.)))
  extra=(a.p.lengths[j:j+2].sum()-length(u+v))*1.e3
  leg.append(knee);slack.append(extra)
 v=np.gradient(center,1./96.,axis=0);acc=np.gradient(v,1./96.,axis=0)
 out=np.c_[time,center-[35.621,77.85,1.23],a.pos[:,0]-[35.621,77.85,1.23],np.stack(leg,1),np.stack(slack,1),v,acc]
 return out
def show(a):
 data=metrics(a)
 for f in range(1024,1052):
  if f<1036 and f%2==1:continue
  row=data[I(f)]
  print('%d CM'%f,np.rint(row[1:4]*1000.).astype(int),'hips',np.rint(row[4:7]*1000.).astype(int),'knee',np.round(row[7:9],1),'slack',np.round(row[9:11],1),'v_z',round(float(row[13]),2),'a_z',round(float(row[16]),2))
if __name__=='__main__':show(Actor(626))
