from actual import *
def profile(n,s,step=4.,start=1,end=79):
 d=Motion(n)
 j=9 if s==1 else 16
 ts=np.arange(start,end+.01,step)
 pts=d.p[:,j]+.09*(d.r[:,j]@PALM[s])[:,:,0]
 k=d.at(np.arange(1.,100.25,.25))
 f=d.f[k]
 v=np.gradient(pts[k],f,axis=0)*24.
 r=d.r[k,j]@PALM[s]
 u=d.p[k,j]-d.p[k,j-1];u=unit(u*[1.,1.,0.])
 fore=r[:,:,0];norm=r[:,:,2]
 b=unit(np.cross(fore,norm))*s
 side=np.cross(u,[0.,0.,-1.])*s
 dot=lambda a,b:(a*b).sum(1)
 x=dot(side,v)
 pitch=np.rad2deg(np.arcsin(fore[:,2]))
 rot=np.rad2deg(np.arctan2(dot(norm,side),-norm[:,2]))
 left=dot(norm,v)
 b2=dot(fore,v)
 angle=np.rad2deg(np.arctan2(x,np.hypot(v[:,2],dot(u,v))))
 i=np.searchsorted(f,ts)
 print(n,s,'f,side,fwd,z,load,edge,pitch,angle')
 print(np.column_stack((f,x,dot(u,v),v[:,2],left,rot,pitch,angle))[i].round(2))
if __name__=='__main__':
 for n in IDS:
  for s in (1,-1):profile(n,s)
