"""Accessory fitting for the brief close pass along the north balcony.
Inputs are the precise undressed head positions and fitted garments on each armature.
Dimensions below are metric. Bind to the head or the chest pattern, as appropriate.
"""
from tailoring import Figure,BONES,H,unit,mat_v
from scipy.spatial.transform import Rotation as Rot
from scipy.interpolate import CubicSpline
from pathlib import Path
from math import sin,cos,pi
import json,sys,os,numpy as np
G=Path(__file__).resolve().parent/'geometry'
near=G/'close'
ta=2*pi
names=json.loads((G/'perf'/'north.json').read_text())['people']
crew={r['seed']:r for r in names}
def normal(a):return np.array(a)/max(1.e-7,np.linalg.norm(a))
def matrix(u,v):
 a=normal(u);z=normal(np.cross(a,v));b=normal(np.cross(z,a))
 return np.stack((a,b,z),axis=1)
def indices(f,m):
 i=np.arange(m*(f-1));j=np.where(i%m==m-1,i-m+1,i+1)
 return np.column_stack((i,j,j+m,i+m))
def poly(f,w):
 return np.asarray(f) if type(w)==str else np.broadcast_to(np.asarray(w),(len(f),len(w)))
def lerp(a,b,t):return (1.-t)*a+t*b
class Ornament(Figure):
 def __init__(self,index):
  super().__init__()
  t=crew[index]
  self.owner=t['name'];self.key=t['key'];self.idx0=index
  self.src=d=np.load(G/'people'/(self.key+'.npz'))
  self.meta=m=json.loads(str(d['meta']))
  self.bones=list(map(str,d['bones']))
  assert self.bones==BONES
  self.body=d['v'].astype(float);self.faces0=d['f']
  self.skel=d['sk'];self.material=d['mi'];self.original=list(map(str,d['materials']))
  self.scale=m['height']/H
  self.rng=r=np.random.default_rng(26003+index*577)
  self.m=mat_v('Head')
  a=self.view('eye');self.e=a[a[:,0]>0.].mean(axis=0)
  self.h=self.meta['height']-self.meta['hip'][2]
  self.female=m['sex']=='female'
  j=self.i=int(self.key[-2:])
  pitch=([.041,-.117,.067,-.058,.156,-.085,.043,-.061,.051,.035,-.097,.129][j] if self.female else .019*cos(j))
  tilt=([-.02,.07,.035,.045,.112,.039,.081,-.066,.018,.076,-.029,.111][j] if self.female else .042)
  self.origin=np.array([0,self.skel[5,1,1]-.011,self.h])
  self.axis=Rot.from_euler('xy',[tilt,pitch]).as_matrix()
 def ids(self,key):
  return np.unique(self.faces0[self.material==self.original.index(key)])
 def view(self,key):return self.body[self.ids(key)]
 def world(self,x):return self.origin+np.asarray(x)@self.axis.T*self.scale
 def strand(self,pts,r,key,wt='Head',sides=7,start=None):
  pts=np.asarray(pts);n=len(pts)
  d=unit(np.gradient(pts,axis=0));r=np.broadcast_to(np.asarray(r),(n,))[:,None,None]
  if start is None:start=[0,0,1] if abs(d[0,2])<.84 else [1,0,0]
  # Parallel-transport the cross-section to prevent an axial flip along the curved wire.
  u=[];start=normal(start)
  for a in d:
   start=normal(start-np.dot(start,a)*a)
   u.append(start)
  u=np.array(u);v=np.cross(d,u);t=np.arange(sides)*ta/sides
  cloud=pts[:,None]+r*(u[:,None]*np.cos(t)[None,:,None]+v[:,None]*np.sin(t)[None,:,None])
  self.add(cloud.reshape((-1,3)),indices(n,sides),wt,key)
 def curve(self,vs,r,key,w='Head',n=20,m=8):
  l=np.cumsum(np.r_[0.,np.linalg.norm(np.diff(vs,axis=0),axis=1)])
  self.strand(CubicSpline(l,vs,bc_type='natural')(np.linspace(0,l[-1],n)),r,key,w,m)
 def bead(self,p,s,k,w='Head',axis=None,n=12,b=8):
  self.ellipsoid(np.array(p),np.broadcast_to(s,3),w,k,n,b,axis)
 def specs(self,oval=1.0,shade='patina',fitting=1.):
  # The lens centres follow the actual eye separation. Fine wire sides hook over the ears.
  s=self.scale;px,py,pz=self.e
  dx=px*1.029;dy=py-.023*s;dz=pz-.003*s
  ring=.02125*s*np.clip(dx/.031,.93,1.06)
  short=.0171*s*oval
  q=shade;t=np.linspace(0,ta,53)
  def front(xx,zz):return np.array([xx,dy+.068*abs(xx)+.067*(zz-dz),zz])
  for side in (-1,1):
   c=front(dx*side,dz)
   path=np.array([front(side*(dx+ring*cos(u)),dz+short*sin(u)) for u in t])
   self.strand(path,.00102*fitting,q,sides=8,start=(0,1,0))
   # A very low power lens. A continuous, faint glint follows the curvature.
   v=[]
   for r in np.linspace(.001,.988,7):
    for u in t[:-1]:
     p=front(side*(dx+r*ring*cos(u)),dz+short*r*sin(u));p[1]-=.0026*(1-r*r);v.append(p)
   ff=indices(7,52)
   if side>0:ff=ff[:,::-1]
   self.add(v,ff,'Head','lenses')
   h=path[0].copy();h[2]+=.0018
   pin=h+np.array([side*.0045,-.0001,.0002])
   self.bead(pin,(.0034,.0016,.0021),q)
   self.bead(pin+np.array([0,-.0017,.0002]),.0011,'steel',n=7,b=5)
   self.strand([h,pin],.00138,q)
   p0=h+np.array([side*.0068,.0004,.0005])
   ymid=py+.076*s
   self.curve([pin,p0,[side*.067*s,dy+.018,dz+.001],[side*.075*s,dy+.056,dz+.005],[side*.078*s,ymid,dz+.009],[side*.079*s,ymid+.026,dz+.013],[side*.078*s,ymid+.04,dz+.009],[side*.078*s,ymid+.048,dz-.002],[side*.077*s,ymid+.051,dz-.023]],.00138,q,n=32)
   self.bead([side*.077*s,ymid+.051,dz-.023],(.00183,.00182,.004),q)
   # Nose pads lean toward the sides of the bridge.
   z=front(side*(dx-ring),dz-.0028)
   anchor=np.array([side*.0095*s,py-.0128*s,dz-.004])
   self.curve([z,z+[0,.005,.0003],anchor],.00084,q,n=9)
   self.bead(anchor,(.0013,.0045,.0052),'bone',axis=Rot.from_euler('z',side*.30).as_matrix())
  arc=[]
  for f in np.linspace(-1.,1.,31):
   xo=dx-.974*ring
   arc.append((xo*f,dy+.0011-.00166*(1.-f*f),dz+short*.21+.0082*np.cos(f*pi*.5)**2))
  self.strand(arc,.00136,q,sides=8)
  print('wire',self.idx0,'rim width %.1f mm'%((dx+ring+.0068)*2.e3))
 def tie(self,k='silk',small=False):
  # Extend the old simple bow with two curled blades gathered into the centre.
  s=self.scale;z=self.skel[4,0,2]-.028*s;y=self.skel[4,0,1]
  w='Chest';m=30;t=np.linspace(0.,ta,m,endpoint=False)
  for sign in (-1,1):
   v=[];edge=[];u=[]
   var=1.013 if sign<0 and self.i%2 else .976
   for j,d in enumerate(np.linspace(0.,1.,23)):
    # Four distinct folded sections across each wing and the pinched end.
    g=.015*.7+.014*np.power(np.sin(np.pi*.5*d),.775)
    g*=var+.061*(1-d)
    q=.0145+.0062*np.sin(np.pi*.997*d)
    a=.0115+.051*d
    if small:a-.002*d
    for ang in t:
     st=np.sign(sin(ang))*abs(sin(ang))**.748;ct=np.sign(cos(ang))*abs(cos(ang))**.83
     x=sign*(a+.0049*d**3*st-.00085*d*ct)
     zz=.0049*(d-.23)+g*st
     yy=-.101+q*ct+.0038*(1-d*.71)*np.sin(8.1*st+.81*d+(.15 if sign>0 else -.53))-.0019*d+.0013*st
     v.append([s*x,y+s*yy,z+s*zz])
    edge.append(v[-m])
   ff=indices(23,m)
   if sign<0:ff=ff[:,::-1]
   self.add(v,ff,w,k)
   # Side return seam, with a darker folded band just inside it.
   v=np.asarray(v).reshape(23,m,3)
   self.strand(np.vstack((v[-1],v[-1,0][None])),.00084,'edge',w,sides=5)
   c=v[-1].mean(0)
   inner=v[-1]*.67+c*.33;inner[:,0]-=sign*.0055
   self.add(np.vstack((v[-1],inner)),indices(2,m),w,'shade')
   inner2=inner*.14+c*.86;inner2[:,0]-=sign*.0109
   self.add(np.vstack((inner,inner2)),indices(2,m),w,'shade')
   self.strand(v[:,m//2]+[.0,-.0001,.0002],.00055,'edge',w,sides=5)
  # Tailored rounded knot hides the meeting of the two wings.
  nr=32;q=np.linspace(0,ta,nr,endpoint=False)
  vv=[]
  for zz,u in [(-.0191,.37),(-.0172,1.),(-.0149,1.05),(-.0097,1.01),(-.0044,.972),(.0001,.948),(.008,.965),(.0142,1.01),(.0181,1.),(.0192,.36)]:
   for a in q:
    side=lambda x:np.sign(x)*abs(x)**.564
    vv.append([s*(.0168*side(cos(a))*u+.049*zz),y+s*(-.1056+.02*u*side(sin(a))+.00117*sin(540*zz+sin(a)*2)),z+s*zz])
  self.add(vv,indices(10,nr),w,k)
  # Metal collar stud immediately below the bow.
  if self.i%2==0:self.bead((0.,y-.113*s,z-.0214*s),(.0049,.0045,.0049),'stud',w)
 def ears(self,kind='pearl',drop=.0097):
  x,y,z=self.e
  for sign in [-1,1]:
   pts=self.view('skin')
   sel=pts[(pts[:,0]*sign>.063*self.scale)&(pts[:,2]<z-.013)&(pts[:,2]>z-.062)&(pts[:,1]>(y+.041))&(pts[:,1]<(y+.109))]
   if len(sel)<4:continue
   best=np.lexsort((sel[:,1],sel[:,2]))[0]
   av=sel[sel[:,2]<sel[best,2]+.0105]
   ctr=av.mean(axis=0)
   a=av[np.argmax(av[:,0]*sign-av[:,1]*.64-abs(av[:,2]-ctr[2]))]
   base=a+np.array([sign*.0008,-.0021,.00002])
   self.bead(base,.0035,'stud')
   self.bead(base+[.00052*sign,-.0024,.00017],.0024,kind)
   if drop:
    self.curve([base,base+[sign*.0012,-.0018,-drop*.54],base+[-.0012*sign,.0004,-drop]],.00092,'gold',n=7,m=5)
    self.bead(base+[-.0012*sign,.0004,-drop-.0038],(.0041,.0043,.00596),kind)
 def buttonhole(self,loc=.114,shade='poppy',size=.98):
  ids=self.ids('lapel')
  pts=self.body[ids]
  # Tie the flower to a real point on the lapel and preserve the same skinning weight.
  target=np.array([.112*self.scale,0.,self.skel[4,0,2]-.142*self.scale])
  ix=np.argmin(np.linalg.norm((pts-target)*[1.,0.,1.],axis=1))
  q=pts[ix];w=self.src['w'][ids[ix]]/255.;s=self.scale*size
  org=q+np.array([.006,-.022,.008])*s
  def leaf(side,f,offset):
   r=normal([side*.64,-.48,.81]);d=normal([.75,.19,-side*.55])
   p=q+s*np.array([0,-.004,0])+offset
   v=[]
   for a in np.linspace(0.,1.,15):
    for b in [-1,0,1]:
     width=.009*pow(np.sin(pi*a)+.001,.81)*(1+sin(a*29.)*.092)
     v.append(p+s*(a*f*r+(width*b)*d+np.array([0,-.0035*(1-abs(b))*sin(pi*a)+.2*a*a*f,.0])))
   fs=[(i+j,i+j+1,i+j+4,i+j+3) for i in range(0,42,3) for j in [0,1]]
   self.add(v,fs,w,'sprig')
  leaf(-1,.052,[0.,0,0]);leaf(1,.0465,[-.002,0,-.001])
  self.curve([q+[.014,-.0045,-.047],q+[.009,-.011,-.018],org],.00162,'sprig',w,n=14)
  self.bead(org,(.013,.0085,.0125),shade,w)
  for j in range(27):
   a=j*2.3999;t=(j+.5)/27.;h=(.0059+.016*t)*s
   R=np.array([cos(a),-.12+.22*t,sin(a)])
   B=np.array([sin(a),.042,-cos(a)])
   v=[]
   for k in range(6):
    u=k/5.
    for l in np.linspace(-1.,1.,10):
     # Folded petal lip and a gently serrated, lighter top edge.
     yy=.002-(.0105+.0128*(1.-t))*u+.00597*l*l*u
     v.append(org+(h*(.34+.73*u-.082*l*l)+.0014*cos(7.4*l+.31*j)*u)*R+h*l*(.118+.634*u)*B+s*np.array([0,yy+.0014*sin(13*l+j)*u,0]))
   ff=[(10*i+k,10*i+k+1,10*i+k+11,10*i+k+10) for i in range(5) for k in range(9)]
   self.add(v,ff,w,shade+('2' if j%3==1 else ''))
 def brim(self,k='edge'):
  mode=self.meta['hat'];s=self.scale;i=self.i
  if mode=='none':return
  if mode=='silk':rx,ry,z=.158,.177,-.051
  elif mode=='bowler':rx,ry,z=.152,.166,-.044
  elif mode in ('straw','broad'):
   rx=[.196,.177,.181,.212,.174,.198,.201,.226,.178,.188,.201,.175][i] if self.female else .151+.009*cos(i)
   ry=rx*1.067
   lip=[.0,.014,.004,.011,.024,-.002,.026,.018,.006,.012,-.005,.018][i] if self.female else .003
   z=-.069+lip
  else:return
  def band(dx,z0,r,c,n=104):
   t=np.linspace(0.,ta,n)
   v=self.world(np.column_stack(((rx+dx)*np.sin(t),-(ry+dx)*np.cos(t),np.full_like(t,z0))))
   self.strand(v,r,c,sides=6)
  band(.0014,z,.00185,k)
  if self.female:
   band(.00175,z+.0038,.00094,'lace')
   if self.idx0 in (134,137):
    # Scalloped lace beneath the forward edge of the brim.
    for step in range(67):
     t=ta*(step+np.linspace(0.,1.,8))/67.
     arc=np.sin(np.linspace(0.,pi,8))
     d=-.0008+arc*.0014
     v=np.column_stack(((rx+d)*np.sin(t),-(ry+d)*np.cos(t),z-.0015-.00485*arc))
     self.strand(self.world(v),.00081,'lace',sides=4)
     if step%2==1:self.bead(self.world(v[4]),.00181,'pearl',n=7,b=5)
 def save0(self,file):
  p=near/(file+'.npz')
  vv=np.concatenate(self.p);ff=np.concatenate(self.faces);ww=np.concatenate(self.w);mi=np.concatenate(self.mi)
  ww/=np.maximum(.00001,ww.sum(axis=1)[:,None])
  assert vv.shape[0]==ww.shape[0] and np.isfinite(vv).all() and ff.shape[0]==mi.shape[0] and np.min(ww.sum(1))>.995 and ff.max()<len(vv)
  np.savez(p,v=vv.astype('f'),w=np.uint8(np.round(ww*255)),f=ff.astype('i'),mi=mi.astype('i'),fit=getattr(self,"fit",np.zeros((0,3),"f")),mats=self.materials,bones=BONES)
  return dict(name=self.owner,key=self.key,file=file,mats=self.materials,verts=len(vv),tris=len(ff))
def prepare():
 rec={}
 for n in [129,130,131,132,133,134,135,136,137,138,139,140,141,142,143,144,145,146]:
  o=Ornament(n)
  from tailoringclose import shape
  if n in [129,130,131,134,135,136,141,142,144,145,146]:shape(o)
  if not o.female:
   o.tie()
   if n in [136,143]:o.specs()
   if n in [135,144]:o.buttonhole(shade='poppy' if n==135 else 'cream',size=1.09 if n==135 else .917)
  if o.female:
   o.ears('pearl' if n%2==0 else 'garnet',drop=.0106 if n in [130,134,138,141] else 0)
   if n in (132,):o.specs(.908,'steel',.83)
  import grooming3
  if n in (130,131,132,134,135,136,137,138,141,142,144,145):grooming3.eye(o)
  if n==135:grooming3.brush(o)
  if o.meta['hat']!='none':o.brim('edge' if not o.female else 'braid')
  if not o.p:continue
  r=o.save0('silver%03d'%n)
  print(n,r['name'],r['key'],r['verts'],r['tris'])
  rec[str(n)]=r
 (near/'silver.json').write_text(json.dumps(rec,indent=1))
 print('Total',sum(o['verts'] for o in rec.values()),sum(o['tris'] for o in rec.values()),len(rec))
if __name__=='__main__':prepare()
