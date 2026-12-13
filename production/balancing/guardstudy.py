from geometry import *
def anatomy(h):
 t,y,z=h.q.T
 parts=sorted([ix for ix in components(h,t>112.) if len(ix)>15],key=lambda ix:y[ix].mean())
 thumb=max(components(h,y< -53.),key=len)
 fingers=[thumb,*parts]
 tips=[thumb[y[thumb]<y[thumb].min()+7.]]+[ix[t[ix]>t[ix].max()-7.] for ix in parts]
 labels=np.zeros(len(t),'i')
 for i,p in enumerate(fingers):labels[p]=i+1
 h.digits=fingers;h.tips=tips;h.label=labels
 return h
def jac(a,h,f):
 i=I(f);r=a.W[i]@a.A[i,h.j]@h.axis;w=a.pos[i,h.j]+r@np.array([.10,-.008,0.])
 ux=project(w+r.T*.001,f)[:,:2]-project(w,f)[:2]
 return r,ux
def summary(h):
 q=h.q;old=h.local[I(1034.)];t,y,z=q.T
 print('reference spread',np.round(length(old-q).max(),2),'delta range F1020-1050',np.round(np.max(length(h.local[I(1020.):I(1050.)+1]-old)),6))
 for j,p in enumerate(h.digits):
  x=(q[p,0] if j else -q[p,1]);u=round(x.min()/10.)*10;l=round(x.max()/10.)*10
  print('digit',j,'count',len(p),'raw',np.round(q[h.tips[j]].mean(0),1),np.round(old[h.tips[j]].mean(0),1))
  for xi in range(u,l+1,10):
   ix=p[abs(x-xi)<5.]
   if len(ix)<3:continue
   print(xi,*np.round(q[ix].mean(0),1),'width',np.round(np.ptp(q[ix],axis=0)[1:],1),'curled',*np.round(old[ix].mean(0),1))
def pose(a,h):
 for f in [1020,1023,1026,1028,1031,1033,1035,1037,1040,1042,1044,1046,1048,1050]:
  i=I(f);M,J=jac(a,h,f)
  shoulder=a.pos[i,14];elbow=a.pos[i,15];wrist=a.pos[i,16]
  angle=np.rad2deg(np.arccos(np.clip(dot(unit(elbow-shoulder),unit(wrist-elbow)),-1.,1.)))
  old=project(h.world[i],f)[:,:2];tips=np.vstack([old[ix].mean(0) for ix in h.tips])
  tipward=unit(J[0]);normal=np.array([tipward[1],-tipward[0]])
  cap=near(h.world[i],prop('rails').mesh)[0].min()
  print('pose',f,'w',np.round(wrist,3),'elbow',round(float(angle),1),'clear mm',int(cap*1000),'n',np.round(M[:,2],2),'dx',np.round(J[:,0],2),'dy',np.round(J[:,1],2),'tips',np.rint((tips-tips[1])@normal).astype(int))
def body(a,h):
 p=a.p
 for f in [1020,1026,1030,1033,1036,1039,1042,1044,1046,1048,1050]:
  i=I(f);print('arm',f)
  for j in (14,15,16):
   print(P.BONES[j],'loc',np.round(a.pos[i,j],3),'link',np.round(unit(a.ends[i,j]-a.pos[i,j]),2),'q',np.round(p.raw[i,j],3))
def run():
 h=anatomy(part(mesh(627),16));a=Actor(627)
 summary(h);pose(a,h);body(a,h)
if __name__=='__main__':run()
