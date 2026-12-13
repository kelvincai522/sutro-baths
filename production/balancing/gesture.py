from guardstudy import *
import balancing as D
def candidates():
 m=mesh(627);a=Actor(627);h=anatomy(part(m,16));p=a.p
 D._guard(p);a.pose(p)
 h.shift=D._invite(time,h.q);h.new=h.local+h.shift
 a.attach(h.ids,h.shift@h.axis.T*.001)
 return a,h
def kinetics(a,h):
 p=a.p;print('arm elbow',np.round([p.audit['elbow'].min(),p.audit['elbow'].max()],2),'min slack',round(-p.audit['reach'].max()*1.e3,1))
 region=(time>=1020.)&(time<=1050.)
 for name in ['old','new']:
  q=p.q if name=='new' else mesh(627).q
  for j in [14,15,16]:
   e=matrix(q[:,j]);prev=matrix(mesh(627).q[:,j])
   angles=Rotation.from_matrix(e@T(prev)).magnitude()
   speed=Rotation.from_matrix(e[1:]@T(e[:-1])).magnitude()*96.
   print(name,j,'speed deg/s',round(float(np.rad2deg(speed[region[1:]].max())),2),'peak motion',round(float(np.rad2deg(angles.max())),2))
def strain(h,q):
 mx=[];issues=[]
 for i,f in enumerate(time):
  if f<1020 or f>1148:continue
  v=q[i];tri=h.tri;ed=h.edges
  s=stress(h.q,v,tri,ed);mx.append([f,*s]);n,p=selfhit(v,tri)
  if n:issues.append((f,n))
 arr=np.array(mx)
 print('stress area minmax, normal, flipped, edges minmax',np.round([arr[:,1].min(),arr[:,2].max(),arr[:,3].min(),arr[:,4].max(),arr[:,5].min(),arr[:,6].max()],3),'events',cluster(issues))
 for col,k in [(1,np.argmin),(2,np.argmax),(3,np.argmin),(5,np.argmin),(6,np.argmax)]:
  j=k(arr[:,col]);f=arr[j,0];area,normal,stretch=stress(h.q,q[I(f)],tri,ed,True)
  ids=tri if col<5 else ed
  vals={1:area,2:area,3:normal,5:stretch,6:stretch}[col]
  print(' ',col,f,np.round(arr[j,col],3),np.rint(h.q[ids[k(vals)]].mean(0)).astype(int))
def sequence(a,h):
 m=h.m;old=Actor(627);v=a.sequence(h);rails=prop('rails').mesh
 e=length(v-h.world)*1.e3
 print('peak displacement mm',round(e.max(),1),'at',time[np.argmax(e.max(1))])
 for f in range(1021,1050,2):
  i=I(f);new=v[i];w=h.world[i]
  p=project(new,f)[:,:2];pr=project(w,f)[:,:2]
  tip=np.array([p[ix].mean(0) for ix in h.tips])
  print('frame',f,'clear mm',int(near(new,rails)[0].min()*1e3),'diff px',np.rint((p-pr).mean(0)).astype(int),'tips',np.rint((tip-tip[1])).astype(int).tolist())
def run():
 a,h=candidates();kinetics(a,h);strain(h,h.local);strain(h,h.new);sequence(a,h)
if __name__=='__main__':run()
