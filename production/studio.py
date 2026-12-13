"""Geometry tools for the Sutro Baths reconstruction. Distances are in metres."""
import bpy, math, os, random, sys, time, numpy as np
from mathutils import Vector as V, Matrix, Quaternion, Euler
from math import pi, sin,cos,tan,atan2,hypot,sqrt,radians as rad, degrees as deg, exp
from pathlib import Path
from contextlib import contextmanager
from functools import lru_cache
ROOT=Path(__file__).parent.resolve()
ASSETS=ROOT/'assets'
ART=ROOT/'art'
PRE=ROOT/'previews'
OUT=ROOT.parent/'outputs'
TAU=2*pi
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
scene=bpy.context.scene
rng=random.Random(1896)
rand=rng.uniform
choose=rng.choice
t0=time.time()
def log(s):
 print('SUTRO  %6.2fs  '%(time.time()-t0)+str(s),flush=True)
def steps(a,b,n):
 for i in range(n+1):yield a+(b-a)*i/n
def space(a,b,pitch):
 n=max(1,round(abs(b-a)/pitch))
 return steps(a,b,n)
def norm(a):
 return V(a).normalized()
def rv(a):
 return Matrix.Rotation(a,3,'Z')
def rx(a):
 return Matrix.Rotation(a,3,'X')
def ry(a):
 return Matrix.Rotation(a,3,'Y')
def cv3(t):
 return tuple(float(x) for x in t)
def lin(c):
 if isinstance(c,str):
  c=c.lstrip('#');c=tuple(int(c[i:i+2],16)/255 for i in range(0,6,2))
  return tuple((x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4) for x in c)
 if isinstance(c,(int,float)):return (c,c,c)
 return tuple(c[:3])
def rgba(c):
 return (*lin(c),1)
def scale(c,v):
 return tuple(x*v for x in lin(c))
def mixrgb(c,d,a):
 return tuple(x*(1-a)+y*a for x,y in zip(lin(c),lin(d)))
def base(scene):
 bpy.ops.wm.read_factory_settings(use_empty=True)
def coll(name):
 if isinstance(name,bpy.types.Collection):return name
 if not name: return scene.collection
 co=bpy.data.collections.get(name)
 if co is None:
  co=bpy.data.collections.new(name)
  scene.collection.children.link(co)
 return co
def link(ob,co=None):
 coll(co).objects.link(ob)
 return ob
def obj(n,data,co=None):
 return link(bpy.data.objects.new(n,data),co)
def inst(src,co,at,turn=0,size=1,name=''):
 o=src.copy();link(o,co)
 if name:o.name=name
 o.location=at
 if isinstance(turn,(int,float)):o.rotation_euler[2]=turn
 else:o.rotation_euler=turn
 o.scale=(size,)*3 if isinstance(size,(float,int)) else size
 return o
def empty(n,co,at=(0,0,0)):
 ob=obj(n,None,co);ob.empty_display_size=.25; ob.location=at;return ob
def bevel(obj,width=.01,seg=2):
 if width<=0:return
 mo=obj.modifiers.new('Eased edges','BEVEL')
 mo.width=width;mo.segments=seg;mo.limit_method='ANGLE';mo.angle_limit=.5
 mo.harden_normals=True;mo.use_clamp_overlap=False
 mo=obj.modifiers.new('Face weighted highlights','WEIGHTED_NORMAL');mo.keep_sharp=True
def fastmesh(name,verts,faces,mi=None,sms=None,uv=None,mat=None,co=None):
 me=bpy.data.meshes.new(name)
 verts=np.asarray(verts,dtype=np.float32).reshape(-1,3)
 me.vertices.add(len(verts));me.vertices.foreach_set('co',verts.ravel())
 if isinstance(faces,np.ndarray):
  count=np.full(len(faces),faces.shape[1],np.int32); vid=faces.astype(np.int32,copy=False).ravel()
 else:
  count=np.fromiter(map(len,faces),dtype=np.int32,count=len(faces))
  import itertools
  vid=np.fromiter(itertools.chain.from_iterable(faces),dtype=np.int32,count=int(count.sum()))
 starts=np.cumsum(count,dtype=np.int32)-count
 me.loops.add(len(vid));me.loops.foreach_set('vertex_index',vid)
 me.polygons.add(len(starts));me.polygons.foreach_set('loop_start',starts)
 if mat is not None:
  for m in mat:me.materials.append(m)
 if mi is not None:me.polygons.foreach_set('material_index',np.ascontiguousarray(mi,dtype=np.int32))
 if sms is not None:
  if isinstance(sms,bool):sms=np.full(len(starts),sms,bool)
  me.polygons.foreach_set('use_smooth',np.ascontiguousarray(sms,dtype=bool))
 if uv is None and mat and any(m.get('metre_uv') for m in mat):
  aa=verts[vid[starts]];bb=verts[vid[starts+1]];cc=verts[vid[starts+2]]
  primary=np.abs(np.cross(bb-aa,cc-aa)).argmax(axis=1)
  which=np.repeat(primary,count)
  uv=np.empty((len(vid),2),np.float32)
  uv[:,0]=verts[vid,(which==0).astype(np.int32)]
  uv[:,1]=verts[vid,np.where(which==2,1,2)]
 if uv is not None and len(uv)>0:
  layer=me.uv_layers.new(name='UVMap',do_init=False)
  layer.data.foreach_set('uv',np.ascontiguousarray(uv,dtype=np.float32).ravel())
 me.update()
 return obj(name,me,co)
@lru_cache(None)
def circle(n):
 return [(math.cos(i*TAU/n),math.sin(i*TAU/n)) for i in range(n)]
class B:
 """Batch geometry into logical objects. Local front is -Y, up is Z."""
 def __init__(self,name,co=None,uv=False):
  self.name=name;self.co=co;self.verts=[];self.faces=[];self.mi=[];self.sm=[];self.uv=[] if uv else None
  self.mats=[];self.mids={};self.rot=None;self.loc=None
 @contextmanager
 def at(self,at=(0,0,0),a=0):
  loc,rot=self.loc,self.rot
  r=rv(a) if isinstance(a,(int,float)) else a
  if rot is not None:self.loc,self.rot=loc+rot@V(at),rot@r
  else:self.loc,self.rot=V(at),r
  try:yield self
  finally:self.loc,self.rot=loc,rot
 def pts(self,ps):
  n=len(self.verts)
  if self.rot is not None:
   R=self.rot;P=self.loc
   self.verts.extend(tuple(P+R@V(p)) for p in ps)
  else:self.verts.extend(tuple(p) for p in ps)
  return n
 def mid(self,m):
  if isinstance(m,int):return m
  if m not in self.mids:
   self.mids[m]=len(self.mats);self.mats.append(m)
  return self.mids[m]
 def face(self,f,m,s=False,uv=None):
  self.faces.append(f);self.mi.append(self.mid(m));self.sm.append(s)
  if self.uv is not None:
   if uv is not None:self.uv.extend(uv)
   else:
    verts=self.verts;a,b,c=(V(verts[i]) for i in f[:3])
    n=(b-a).cross(c-a);ax=max(range(3),key=lambda j:abs(n[j]))
    i,j=[(1,2),(0,2),(0,1)][ax]
    self.uv.extend((verts[k][i],verts[k][j]) for k in f)
 def poly(self,points,m,s=False,uv=None):
  points=list(points);b=self.pts(points)
  self.face(tuple(range(b,b+len(points))),m,s,uv)
 def quad(self,p,q,r,t,m,uv=None,s=False):
  b=self.pts((p,q,r,t));self.face((b,b+1,b+2,b+3),m,s,uv)
 def flat(self,x1,x2,y1,y2,z,m,uv=None):
  self.quad((x1,y1,z),(x2,y1,z),(x2,y2,z),(x1,y2,z),m,uv)
 def pano(self,x1,x2,z1,z2,y,m,uv=None):
  self.quad((x1,y,z1),(x2,y,z1),(x2,y,z2),(x1,y,z2),m,uv)
 def cuboid(self,p,u,v,w,m,tex=None):
  # Right-handed half-vectors
  p,u,v,w=V(p),V(u),V(v),V(w)
  b=self.pts((p-u-v-w,p+u-v-w,p+u+v-w,p-u+v-w,p-u-v+w,p+u-v+w,p+u+v+w,p-u+v+w))
  j=self.mid(m)
  fs=((b,b+3,b+2,b+1),(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7))
  if self.uv is None:
   self.faces.extend(fs);self.mi.extend([j]*6);self.sm.extend([False]*6)
  elif tex is not None:
   x,y,z=2*u.length,2*v.length,2*w.length
   ox,oy=tex[:2]
   for f,(du,dv) in zip(fs,((y,x),(x,y),(x,z),(y,z),(x,z),(y,z))):
    uv=((ox,oy),(ox+du,oy),(ox+du,oy+dv),(ox,oy+dv))
    # Orient timber grain along its long axis
    if (du>dv)==(len(tex)<3 or tex[2]):uv=tuple((y,x) for x,y in uv)
    self.face(f,j,False,uv)
  else:
   for f in fs:self.face(f,j)
 def box(self,p,dims,m,a=0,tex=None):
  x,y,z=[d*.5 for d in dims]
  if not a:self.cuboid(p,(x,0,0),(0,y,0),(0,0,z),m,tex)
  else:
   r=rv(a) if isinstance(a,(float,int)) else a
   self.cuboid(p,r@V((x,0,0)),r@V((0,y,0)),r@V((0,0,z)),m,tex)
 def span(self,a,b,m,tex=None):
  self.box(tuple((x+y)*.5 for x,y in zip(a,b)),tuple(abs(x-y) for x,y in zip(a,b)),m,tex=tex)
 def beam(self,p,q,w,h,m,up=Z,tex=None):
  p,q=V(p),V(q);d=q-p
  if d.length<1e-7:return
  v=V(up).cross(d)
  if v.length<1e-5:v=Y.cross(d)
  v.normalize();z=d.cross(v).normalized()
  self.cuboid((p+q)*.5,d*.5,v*(w*.5),z*(h*.5),m,tex)
 def barrel(self,p,q,r,m,n=12,r2=None,caps=True,s=True,up=Z):
  p,q=V(p),V(q);d=q-p
  if d.length<1e-6:return
  v=V(up).cross(d)
  if v.length<1e-6:v=Y.cross(d)
  v.normalize();z=d.cross(v).normalized()
  if r2 is None:r2=r
  vs=[v*x+z*y for x,y in circle(n)]
  b=self.pts([p+h*r for h in vs]+[q+h*r2 for h in vs]);j=self.mid(m)
  if caps:
   self.face(tuple(range(b+n-1,b-1,-1)),j)
   self.face(tuple(range(b+n,b+2*n)),j)
  for i in range(n):
   k=b+(i+1)%n
   self.face((b+i,k,k+n,b+i+n),j,s)
 def col(self,x,y,z1,z2,r,m,n=12,r2=None,caps=True):
  self.barrel((x,y,z1),(x,y,z2),r,m,n,r2,caps)
 def lathe(self,loc,rs,m,n=16,axis=Z,s=True,scale=(1,1),caps=True):
  p=V(loc);w=norm(axis);u=Y.cross(w)
  if u.length<1e-5:u=Z.cross(w)
  u.normalize();v=w.cross(u);u*=scale[0];v*=scale[1]
  b=self.pts(p+w*z+(u*x+v*y)*r for z,r in rs for x,y in circle(n))
  if caps:self.face(tuple(range(b+n-1,b-1,-1)),m)
  for l in range(len(rs)-1):
   k=b+l*n
   for i in range(n):
    t=k+(i+1)%n;self.face((k+i,t,t+n,k+i+n),m,s)
  if caps:self.face(tuple(range(b+(len(rs)-1)*n,b+len(rs)*n)),m)
 def ball(self,p,r,m,n=12,nv=7,axis=Z):
  x,y,z=(r,r,r) if isinstance(r,(float,int)) else r
  self.lathe(p,[(z*sin(a),max(.001,cos(a))) for a in steps(-pi*.5+.035,pi*.5-.035,nv)],m,n,axis,True,(x,y))
 def tube(self,pts,r,m,n=10,close=False,radii=None,s=True):
  ps=[V(p) for p in pts];N=len(ps)
  b=len(self.verts);u=None
  for i,p in enumerate(ps):
   d=(ps[(i+1)%N if close else min(N-1,i+1)]-ps[i-1 if i or close else 0]).normalized()
   if u is None:
    u=(Z if abs(d.z)<.94 else Y).cross(d).normalized()
   else:u=(u-d*u.dot(d)).normalized()
   v=d.cross(u);rr=radii[i] if radii is not None else r
   self.pts(p+(u*x+v*y)*rr for x,y in circle(n))
  for i in range(N if close else N-1):
   k=b+i*n;t=b+((i+1)%N)*n
   for j in range(n):
    l=(j+1)%n;self.face((k+j,k+l,t+l,t+j),m,s)
  if not close:
   self.face(tuple(range(b+n-1,b-1,-1)),m);self.face(tuple(range(b+(N-1)*n,b+N*n)),m)
 def ring(self,p,R,r,m,axis=Y,n=32,ns=8):
  d=norm(axis);u=(Z if abs(d.z)<.9 else Y).cross(d).normalized();v=d.cross(u)
  self.tube([V(p)+R*(u*x+v*y) for x,y in circle(n)],r,m,ns,True)
 def grid(self,vs,m,sm=True,uv=None,flip=False):
  ny,nx=len(vs),len(vs[0])
  b=self.pts(p for row in vs for p in row)
  for j in range(ny-1):
   for i in range(nx-1):
    k=b+j*nx+i;f=(k,k+1,k+1+nx,k+nx)
    u=(uv[j][i],uv[j][i+1],uv[j+1][i+1],uv[j+1][i]) if uv is not None else None
    if flip:f=f[::-1];u=u[::-1] if u else None
    self.face(f,m,sm,u)
 def finish(self,width=0,seg=2,co=None,reset=True):
  if not self.verts:return None
  ob=fastmesh(self.name,self.verts,self.faces,self.mi,self.sm,self.uv,self.mats,co or self.co)
  if width:bevel(ob,width,seg)
  if reset:
   self.verts.clear();self.faces.clear();self.mi.clear();self.sm.clear()
   if self.uv is not None:self.uv.clear()
  return ob
def fcurves(block):
 if block.animation_data and block.animation_data.action:
  return block.animation_data.action.fcurves
 return []
def animate(block,prop,fr,vals,index=-1,mode='LINEAR',cycle=False):
 if not block.animation_data:block.animation_data_create()
 an=block.animation_data
 if not an.action:an.action=bpy.data.actions.new(block.name+'  ·  Motion')
 action=an.action
 fr=np.asarray(fr);vals=np.asarray(vals)
 if vals.ndim==1:vals=vals[:,None]
 for k,v in enumerate(vals.T):
  i=k if index<0 else index
  fc=action.fcurves.new(prop,index=i)
  kp=fc.keyframe_points;kp.add(len(fr));kp.foreach_set('co',np.column_stack((fr,v)).astype(np.float32).ravel())
  if mode!='BEZIER':
   val=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items[mode].value
   kp.foreach_set('interpolation',np.full(len(fr),val,np.int32))
  fc.update()
  if cycle:fc.modifiers.new('CYCLES')
 if hasattr(an,"action_slot") and not an.action_slot:an.action_slot=action.slots[0]
def simple_animate(block,prop,keys):
 for f,v in keys:
  setattr(block,prop,v);block.keyframe_insert(data_path=prop,frame=f)
def mark(n,frame):
 scene.timeline_markers.new(n,frame=frame)
UV=((0,0),(1,0),(1,1),(0,1))
