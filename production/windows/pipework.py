"""Bent service runs on the end wall. Preserve the three positions used
in the wider photograph. Saddles land on the framed wall itself."""
from mathutils import Vector as V
from math import sin,cos,pi
import bpy,bmesh,numpy as np
OWNER='Bay 1 • south end'
TAG='Service lines • six lead sleeves and fifteen saddles'
PIPE='Pipe and bracket'
IRON='Weathered ironwork'
LEAD='Lead and zinc • pan flashings'
BRIGHT='Fluted tile • salt grey'
WALL=-30.53
class Tools:
 def __init__(self,bm,mesh):
  self.bm=bm
  self.indices={m.name:j for j,m in enumerate(mesh.materials)}
 def face(self,pts,mat,smooth=False):
  f=self.bm.faces.new(pts);f.material_index=self.indices[mat];f.smooth=smooth
 def tube(self,rings,dial,mat,segments=14):
  # Ring centre, normal to the ring, outside radius. Maintain a
  # consistent binormal along the curved parts of the elbow.
  chain=[]
  for centre,n,r in rings:
   c=V(centre);n=V(n).normalized();u=V(dial).normalized()
   assert abs(u.dot(n))<1.e-5
   v=n.cross(u)
   ring=[]
   for j in range(segments):
    a=2.*pi*(j+.5)/segments
    ring.append(self.bm.verts.new(c+r*(u*cos(a)+v*sin(a))))
   chain.append(ring)
  self.face(list(reversed(chain[0])),mat);self.face(chain[-1],mat)
  for a,b in zip(chain[:-1],chain[1:]):
   for j in range(segments):
    k=(j+1)%segments
    self.face([a[j],a[k],b[k],b[j]],mat,segments>8)
 def straight(self,a,b,r,mat,n=16,end=None):
  axis=(V(b)-V(a)).normalized()
  dial=V((0,1,0)) if abs(axis.y)<.87 else V((1,0,0))
  dial=(dial-dial.dot(axis)*axis).normalized()
  self.tube([(a,axis,r),(b,axis,r if end is None else end)],dial,mat,n)
 def elbow(self,c,one,two,R,r,mat):
  c=V(c);u=V(one);v=V(two)
  ts=[pi*j/20. for j in range(11)]
  self.tube([(c+R*(u*cos(a)+v*sin(a)),v*cos(a)-u*sin(a),r) for a in ts],u.cross(v),mat,16)
 def box(self,centre,size,mat):
  c=V(centre);w,d,h=[.5*s for s in size]
  a=[self.bm.verts.new(c+V((x,y,z))) for z in (-h,h) for x,y in [(-w,-d),(w,-d),(w,d),(-w,d)]]
  for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
   self.face([a[i] for i in face],mat)
 def through(self,x,z,dx=.0):
  y=WALL
  # Iron wall thimble through a broad, square lead sheet, set flush to the
  # shiplap. The reveal thickness covers the small variation in board lift.
  self.box((x,y-.168-dx,z),(.426,.078,.427),LEAD)
  self.straight((x,y-.186-dx,z),(x,y-.235-dx,z),.172,IRON)
  self.straight((x,y-.209-dx,z),(x,y-.269-dx,z),.127,LEAD,end=.108)
  for a in [-1,1]:
   for b in [-1,1]:
    self.straight((x+a*.159,y-.189-dx,z+b*.163),(x+a*.159,y-.226-dx,z+b*.163),.0156,IRON,6)
 def mount(self,x,y,z,horizontal=False):
  # through-bracket, two square lugs, common heel plate and drain
  # under the cast socket. All components overlap a bearing surface.
  self.box((x,WALL-.166,z),(.351,.084,.246),LEAD)
  self.box((x,(WALL-.18+y+.069)*.5,z),(.096,WALL-.18-y-.069,.095),IRON)
  if horizontal:
   a=(x-.045,y,z);b=(x+.045,y,z)
  else:a=(x,y,z-.044);b=(x,y,z+.044)
  self.straight(a,b,.097,IRON)
  for s in (-1.,1.):
   self.straight((x+s*.129,WALL-.201,z),(x+s*.129,WALL-.232,z),.0236,IRON,6)
   if not horizontal:
    self.box((x+s*.104,y+.005,z),(.06,.049,.068),IRON)
    self.straight((x+s*.117,y-.017,z),(x+s*.117,y-.037,z),.0167,LEAD,6)
 def riser(self,j):
  y=WALL-[.483,.507,.498][j]
  x=-4.9+6.*j
  lo=[4.53,4.618,4.537][j]
  z=[15.163,15.069,15.295][j]
  dest=x+[3.92,3.793,3.864][j]
  r=[.072,.076,.069][j];q=.19;R=.161
  # An elbow at the base, a return at the top of the riser and a
  # final 90° bend going into the board wall.
  self.straight((x,WALL+.065,lo),(x,y+R-.007,lo),r,PIPE)
  self.elbow((x,y+R,lo+R),(0,0,-1),(0,-1,0),R,r+.008,PIPE)
  self.through(x,lo,-.048)
  self.straight((x,y,lo+R-.01),(x,y,z-q+.01),r,PIPE)
  self.elbow((x+q,y,z-q),(-1,0,0),(0,0,1),q,r+.008,PIPE)
  self.straight((x+q-.011,y,z),(dest-R+.011,y,z),r,PIPE)
  self.elbow((dest-R,y+R,z),(0,-1,0),(1,0,0),R,r+.008,PIPE)
  self.straight((dest,y+R-.008,z),(dest,WALL+.034,z),r,PIPE)
  self.through(dest,z)
  for yy in (lo+R+.028,z-q-.026):
   self.straight((x,y,yy-.052),(x,y,yy+.052),r+.025,IRON)
  for xx in (x+q+.026,dest-R-.026):
   self.straight((xx-.051,y,z),(xx+.051,y,z),r+.025,IRON)
  self.mount(x+2.045,y,z,True)
  for i,zz in enumerate([6.041,8.391,10.741,13.091]):
   zz+=[0.,-.081,.113][j]
   self.mount(x,y,zz)
   self.straight((x,y,zz+.03),(x,y,zz+.114),r+.017,PIPE,end=r+.012)
   self.straight((x,y,zz+.077),(x,y,zz+.117),r+.02,LEAD)
  # Split screw-coupling on the long horizontal splice.
  xx=x+1.143+.386*j
  self.straight((xx-.063,y,z),(xx+.063,y,z),r+.015,IRON)
  for a in [-.03,.032]:
   self.straight((xx+a-.018,y,z),(xx+a+.018,y,z),r+.025,LEAD)
def apply(sc):
 o=sc.objects[OWNER];m=o.data
 assert TAG not in o
 bm=bmesh.new();bm.from_mesh(m)
 kit=Tools(bm,m)
 remove=set()
 for f in bm.faces:
  if f.material_index==kit.indices[PIPE]:remove.update(f.verts)
  if f.material_index==kit.indices[IRON]:
   z=f.calc_center_median().z
   if min(abs(z-p) for p in (6.041,8.391,10.741,13.091))<.043:
    remove.update(f.verts)
 assert len(remove)==384,len(remove)
 bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
 before=len(bm.verts)
 for j in range(3):kit.riser(j)
 undercroft(kit)
 backing(sc)
 bleed(sc)
 n=len(bm.verts)-before
 assert n>1200 and all(v.is_manifold for v in bm.verts)
 bm.normal_update();bm.to_mesh(m);bm.free()
 m.update(calc_edges=True)
 assert not m.validate(clean_customdata=False)
 o[TAG]=n
 verify(sc)
 return n
def verify(sc):
 ob=sc.objects[OWNER];m=ob.data
 n=ob[TAG]
 assert len(sc.objects[RAIL].data.vertices)==32
 for name in [PIPE,IRON,LEAD]:
  t=bpy.data.materials[name].node_tree
  assert any(n.label==TIDE for n in t.nodes) and all(e.is_valid for e in t.links)
 assert n>1200 and len(m.vertices)==1088+n
 pts=np.empty((len(m.vertices),3),'f')
 m.vertices.foreach_get('co',pts.ravel())
 assert np.isfinite(pts).all()
 for j,x in enumerate((-4.9,1.1,7.1)):
  for xx,z,inside in [(x,[4.53,4.618,4.537][j],.065),(x+[3.92,3.793,3.864][j],[15.163,15.069,15.295][j],.034)]:
   dx,dy,dz=(pts-[xx,WALL+inside,z]).T
   k=(abs(dy)<1.e-4)&(np.hypot(dx,dz)<.081)
   assert np.sum(k)==16
 return n

RAIL='Western head of the tramway'
TIDE='Run marks • shoulders at the joints'
def backing(sc):
 # Remove the disconnected, square test sections that were left
 # behind the timber stacks. Preserve both railway girders and tracks.
 m=sc.objects[RAIL].data
 assert len(m.vertices)==128
 bm=bmesh.new();bm.from_mesh(m)
 select=[v for v in bm.verts if v.co.x>-6.]
 assert len(select)==96
 bmesh.ops.delete(bm,geom=select,context='VERTS')
 assert all(v.is_manifold for v in bm.verts)
 bm.to_mesh(m);bm.free();m.update()
 assert len(m.vertices)==32 and not m.validate()
def undercroft(q):
 # The timbers projecting from the gallery need to meet a bearing,
 # especially where the first strut is visible against pale siding.
 for i in range(6):
  x=.819+2.832*i
  for z in (12.733,14.252):
   q.box((x,WALL-.177,z),(.342,.109,.356),LEAD)
   q.box((x,WALL-.316,z),(.203,.243,.189),'Bare redwood')
   q.box((x,WALL-.364,z-.078),(.227,.314,.061),IRON)
   for d in [-1.,1.]:
    for z0 in (-.123,.122):
     q.straight((x+d*.128,WALL-.202,z+z0),(x+d*.128,WALL-.254,z+z0),.022,IRON,6)
 # The very dark, short rectangular lights just below the return
 # gallery. They are recessed behind a thick painted louver frame.
 for ctr,width in [(2.674,1.586),(4.452,1.535),(8.37,1.49)]:
  z=10.912;y=WALL-.209
  assert min(abs(ctr-(-6.18+k*3.9)) for k in range(7))>width*.5+.179
  q.box((ctr,y,z),(width,.064,.869),'Under the eaves')
  q.box((ctr,y-.085,z+.482),(width+.17,.28,.103),BRIGHT)
  q.box((ctr,y-.086,z-.427),(width+.127,.246,.137),'White lead • exposed face')
  for a in (-1.,1.):
   q.box((ctr+a*(width-.046)*.5,y-.079,z),(.073,.187,.826),'White lead • exposed face')
  for j in range(3):
   x=ctr+(j-1)*width/3.
   q.box((x,y-.109,z),(.035,.146,.842),'Distemper • protected')
  for j in range(4):
   q.box((ctr,y-.067,z-.304+j*.182),(width-.108,.103,.039),IRON)
def bleed(sc):
 # Dampness changes gradually at joints. Wrap the existing run mask
 # smoothly so upright pipes never show a horizontal cut in the finish.
 from outcrop import calc,geom,connect,smooth,noise,vec
 seen=set()
 for m in sc.objects[OWNER].data.materials:
  if m.name in seen:continue
  t=m.node_tree
  for n in list(t.nodes):
   if n.type!='MATH' or n.operation!='FLOORED_MODULO' or abs(n.inputs[1].default_value-2.64)>.0001:continue
   seen.add(m.name)
   original=n.inputs[0].links[0].from_socket
   targets=[e.to_socket for e in n.outputs[0].links]
   position=next(v for v in t.nodes if v.type=='NEW_GEOMETRY').outputs['Position']
   uv=vec(t,'MULTIPLY',position,(4.79,3.58,.781),-3849,3803)
   c=noise(t,uv,1.713,3.73,.663,-3473,3836)
   stretch=calc(t,'MULTIPLY_ADD',c,.327,-.1635,-3026,3857)
   edited=calc(t,'ADD',original,stretch,x=-2781,y=3587)
   connect(t,n,0,edited)
   fade=smooth(t,n.outputs[0],2.24,2.64,1.,0.,-2182,3635)
   height=calc(t,'MULTIPLY',n.outputs[0],fade,x=-1933,y=3500)
   height.node.label=TIDE
   for port in targets:connect(t,port.node,port,height)
   assert all(link.is_valid for link in t.links)
 assert {PIPE,IRON,LEAD}.issubset(seen),seen
 return tuple(sorted(seen))
