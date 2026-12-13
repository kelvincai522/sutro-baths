"""Costume-scale dressing. Source wet fibres follow the moving rig, as do beads along the skin."""
from bathing import *
def triangles(m,n):
 base=(np.arange(m-1)[:,None]*n+np.arange(n)[None,:]).ravel()
 adj=base+(1-n*(base%n==n-1))
 return np.concatenate([np.stack((base,adj,base+n),1),np.stack((adj,adj+n,base+n),1)],0).astype('i')
def normals(v,f):
 a,b,c=v[f].transpose(1,0,2)
 s=np.cross(b-a,c-a)
 out=np.zeros_like(v)
 for x in f.T:np.add.at(out,x,s)
 return unit(out)
class Detail(Asset):
 def addfamily(self,v,wt,mat):
  n,m,h,d=v.shape
  face=triangles(m,h)
  fs=face[None,:,:]+self.tot+np.arange(n,dtype='i')[:,None,None]*(m*h)
  self.verts.append(v.reshape(-1,3))
  self.faces.append(fs.reshape(-1,3))
  self.ids.append(np.repeat(mat,len(face)))
  if wt is None:
   wt=np.zeros((n,len(self.bones)))
   wt[:,self.bone]=1.
  self.weights.append(np.repeat(wt,m*h,axis=0))
  self.tot+=v.size//3
 def strands(self,pts,r,mat,twist=0.,flat=.75,n=4):
  t=unit(np.gradient(pts,axis=1))
  # Parallel transport the first cross section along the short arcs.
  d=unit(pts-[0.,-.046,.681])
  u=unit(np.cross(d,t))
  v=unit(np.cross(t,u))
  co,si=circular(n)
  rad=r[...,None,None]
  q=pts[:,:,None,:]+rad*(u[:,:,None,:]*co+v[:,:,None,:]*si*flat)
  self.addfamily(q,None,mat)
 def longlocks(self,sc,quality=1.):
  rng=self.rng
  # Densely grouped wet strands rise from the temple and fold over the crown.
  for j,(m0,num) in enumerate([(93,11),(79,6),(37,5)]):
   m=round(m0*quality)
   centers=np.linspace(-.987,.987,m)+rng.normal(0.,.012,m)
   spread=.014 if j==0 else .026 if j==1 else .018
   base=np.repeat(centers,num)
   U=base+rng.normal(0,spread,len(base))
   U=U.clip(-1.04,1.04)
   y=abs(U)
   # Irregular widow's peak. Short, converging sideburns start lower than the forelock.
   begin=.545+.059*np.sin(5.71*y)-.061*np.exp(-((U+.027)/.128)**2)
   begin-=.516*ramp(y,.485,.849)
   begin+=.022*np.sin(20.*base+.62)+.012*np.sin(58.*base)+.028*base
   begin+=np.repeat(rng.normal(0,.019,m),num)
   if j==1:begin+=rng.uniform(.003,.456,len(U))
   if j==2:begin+=rng.uniform(.38,1.552,len(U))
   begin=np.maximum(.018,begin+rng.normal(0.,.019,len(U)))
   ext=np.repeat(rng.uniform(.506,1.39,m),num)*np.where(y>.57,1.28,1.)
   end=np.minimum(2.829,begin+ext+rng.normal(0.,.124,len(U)))
   end=np.maximum(begin+.323,end)
   f=np.linspace(0.,1.,19)[None,:]
   s=begin[:,None]*(1.-f)+end[:,None]*f
   drift=np.repeat(rng.normal(.128,.045,m),num)[:,None]+rng.normal(0,.008,len(U))[:,None]
   curve=f*np.pi
   t=U[:,None]
   u=t+(drift+.019*np.sin(base*23.)[:,None])*np.sin(curve)
   u+=.061*t*np.sin(curve*.61)-.091*f*f-.043*np.cos(2.1*curve)*np.sin(curve*.81)
   u+=rng.normal(0.,.0071,(len(U),1))*np.sin(2.51*curve)
   u+=.018*np.sin(4.3*curve+10*t)*(1.-abs(t))*.27
   height=np.repeat(rng.uniform(.43,2.342,m),num)[:,None]
   height+=rng.uniform(-.14,.17,(len(U),1))
   if j>0:height*=1.262
   off=height*(np.maximum(0,np.sin(curve))**.78)-.47+.86*ramp(f,0.,.114)-1.16*ramp(f,.66,1.)
   off+=.134*np.cos(5.*curve+15.*t)
   pts=sc.at(u,s,offset=off,k=ramp(s,.55,.759))
   rad=(rng.uniform(.078,.311,(len(U),1)) if j==0 else rng.uniform(.053,.183,(len(U),1)))*.001
   rad*=1.12
   rz=rad*(.1+.9*ramp(f,0.,.239))*(1.-.938*ramp(f,.676,1.))
   mat=rng.choice([0,1,2,3],size=len(U),p=[.41,.32,.198,.072])
   self.strands(pts,rz,mat,n=4)
  # A few strands adhering to the forehead. Length and curl differ across locks.
  for x0,x1,root,low,bend,count in [(-.442,-.513,.706,.422,-.021,14),(-.271,-.405,.673,.448,.011,7),(-.068,-.223,.722,.343,.037,33),(-.083,-.257,.728,.309,.023,12),(-.006,-.211,.683,.391,.029,14),(.184,.127,.73,.464,.031,4),(.337,.194,.72,.369,.046,10),(.482,.435,.68,.374,-.006,22),(.458,.407,.7,.398,-.015,9),(.52,.469,.692,.322,.041,6),(.634,.612,.588,.27,-.039,15)]:
   f=np.linspace(0,1.,13)[None,:]
   s=root+(low-root+rng.normal(0,.028,(count,1)))*f
   t=x0+rng.normal(0,.017,(count,1))*(1.-f)+(x1-x0+rng.normal(0,.008,(count,1)))*f
   u=t+(bend+rng.normal(0.,.005,(count,1)))*np.sin(f*np.pi*1.45)
   off=.29+rng.normal(0.,.124,(count,1))+.53*np.sin(1.94*np.pi*f)-.712*ramp(f,0.,-.01)
   # The tip lies on the skin, the base lifts slightly.
   off=.171+rng.normal(0.,.108,(count,1))+1.704*np.sin(1.298*np.pi*f)*(1-ramp(f,.5,.82))-.785*(1.-ramp(f,0.,.269))
   pts=sc.at(u,s,offset=off,k=ramp(s,.583,.673))
   rr=rng.uniform(.069,.195,(count,1))*.001*(1.-.954*ramp(f,.484,1.))
   mat=rng.choice([0,1,2,3],count,p=[.52,.32,.12,.04])
   self.strands(pts,rr,mat,n=4)
  # Fine brow hairs across the brow cards.
  v=self.v[np.unique(self.sub('brow'))]
  for side in [-1,1]:
   w=v[v[:,0]*side>0.]
   w=w[(w[:,0].__abs__()>.005)]
   N=116
   q=rng.uniform(.008,.054,N)*side
   wnear=np.argsort(abs(w[None,:,0]-q[:,None]),axis=1)[:,:6]
   xy=w[wnear]
   y=xy[:,:,1].min(1)
   z=xy[:,:,2].mean(1)
   roots=np.stack([q,y-.00008,z+rng.uniform(-.0031,.0013,N)],axis=-1)
   disp=rng.uniform(.002,.0044,N)*side
   dy=np.clip(.688*np.abs(q)/.055,.11,1.)
   dst=roots+np.stack([disp,dy*abs(disp),rng.uniform(.0013,.0042,N)-.068*(abs(q)-.016)],axis=-1)
   s=np.linspace(0.,1.,6)[None,:,None]
   pts=roots[:,None,:]*(1-s)+dst[:,None,:]*s+np.sin(s*np.pi)*np.array([0.,-.00076,.00062])
   rr=rng.uniform(.045,.099,(N,1))*.001*(1.-.911*ramp(s[:,:,0],.338,1.))
   self.strands(pts,rr,rng.choice([0,1,2],N,p=[.37,.43,.2]),n=3)
 def wet(self,rate=1.,amount=1.):
  rng=self.rng
  sub=self.sub('skin')
  v=self.v;norm=normals(v,sub)
  tri=v[sub];a,b,c=tri.transpose(1,0,2)
  center=tri.mean(1)
  x,y,z=center.T
  area=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2.
  face=(abs(x)<.083)&(y<-.058)&(z>.562)&(z<.76)
  shoulder=(abs(x)>.081)&(z>-.147)
  ix=shoulder|face
  prob=(face*6820.+shoulder*2350.)*area*rate
  wi=np.repeat(np.arange(len(sub),dtype=int),rng.poisson(prob))
  f=sub[wi]
  bc=rng.exponential(1.,(len(f),3));bc/=bc.sum(1,keepdims=True)
  p=(v[f]*bc[:,:,None]).sum(1)
  n=unit((norm[f]*bc[:,:,None]).sum(1))
  wt=(self.w[f]*bc[:,:,None]).sum(1)
  # Omit beads on the lips, corneas, finger-webbing and palms.
  x,y,z=p.T
  keep=((abs(x)>.08)|(z<.575)|~(((abs(x)<.054)&(z>.677)&(z<.69))|((abs(x)<.024)&(z<.631)&(z>.606))))&(abs(x)<.476)
  p=p[keep];n=n[keep];wt=wt[keep]
  R=rng.uniform(0.,1.,len(p))
  radius=(.217+1.56*R**3.42)*amount
  radius*=np.where(abs(p[:,0])<.08,.864,1.18)
  radius*=np.where(abs(p[:,0])>.375,.67,1.)
  # Keep adjacent beads distinct.
  tree=cKDTree(p);accept=np.ones(len(p),dtype=bool)
  for i,j in tree.query_pairs(.0046):
   if np.linalg.norm(p[i]-p[j])*1.e3<(radius[i]+radius[j])*1.16:accept[i if radius[i]<radius[j] else j]=False
  radius=radius[accept]*.001
  n=n[accept];p=p[accept];wt=wt[accept]
  u,b=directions(n)
  # Gravity elongates the larger drops along the local tangent.
  down=np.array([0.,.36,-.93])
  mid=unit(np.cross(n,down))
  u=unit(np.where((abs(n@down)>.989)[:,None],u,mid))
  t=unit(np.cross(n,u))
  length=rng.uniform(1.,1.391,len(p))+np.maximum(radius*1e3-.6,0.)*rng.uniform(.01,.55,len(p))
  depth=rng.uniform(.495,.85,len(p))
  for idx in [0,1,2]:
   k=np.searchsorted(np.array([.56,1.033]),radius*1e3)==idx
   if k.sum()==0:continue
   ns=(6,8,10)[idx]; rings=([-.45,.12,.615,1.169,1.536],[-.44,-.033,.386,.815,1.176,1.537],[-.537,-.12,.178,.499,.814,1.139,1.374,1.557])[idx]
   co,si=circular(ns)
   m=k.sum()
   theta=np.array(rings)[None,:,None,None]
   scale=radius[k,None,None,None]
   U=u[k,None,None,:];T=t[k,None,None,:];N=n[k,None,None,:]
   x=co*np.cos(theta);y=si*np.cos(theta)
   z=depth[k,None,None,None]*np.sin(theta)
   pos=p[k,None,None,:]+scale*(x*(1.+.149*y)*U+y*T*length[k,None,None,None]+(z+.064-.041*y)*N)
   self.addfamily(pos,wt[k],np.full(m,4,dtype='i'))
  print('Water',len(p),'radius quantiles, mm',np.quantile(radius*1000.,[0,.5,.9,1.]).round(3))
 def write(self,path):
  f=np.concatenate(self.faces)
  v=np.concatenate(self.verts)
  mi=np.concatenate(self.ids)
  w=np.concatenate(self.weights)
  assert np.isfinite(v).all()
  w0=np.rint(w/w.sum(1,keepdims=True)*255.).astype('i')
  assert w0.min()>=0 and w0.max()<=255
  print('Parts',np.bincount(mi),'vertex count',len(v),'triangles',len(f),'bounds',v.min(0),v.max(0))
  np.savez(path,v=arr(v),f=f.astype('i'),mi=mi.astype('i'),w=w0.astype(np.uint8),bones=self.bones)
def generate():
 o=Detail()
 sc=Scalp(o)
 o.longlocks(sc)
 o.wet(rate=1.04,amount=1.09)
 o.write(P/'close'/'sweep.npz')
if __name__=='__main__':generate()
