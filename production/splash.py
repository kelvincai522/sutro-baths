"""Local fluid bakes with closed-over shot data. Standard editable Blender geometry nodes and shape keys."""
from finishes import *
from pathlib import Path
import json
SURF='13   Splash • resolved water'
BASE=ROOT/'geometry'/'spray'
def controls():
 if 'fluid' not in sys.argv:return []
 spec=sys.argv[sys.argv.index('fluid')+1].split(',')
 out=[]
 for name in spec:
  root=BASE/name
  a=SimpleNamespace(root=root,**json.loads((root/'event.json').read_text()))
  a.sc=cos(a.angle);a.ss=sin(a.angle)
  out.append(a)
 return out
def refine(c,tris,xy,edges,s,nst,pts):
 # Replace a bounded area of water with a conforming, higher-density patch.
 x,y=xy
 nx,ny,nz=c.shape;xo,yo=c.origin
 tx=xo+c.x0*c.sc-c.y0*c.ss;ty=yo+c.x0*c.ss+c.y0*c.sc
 ex=tx+(nx*c.sc-ny*c.ss)*c.dx;ey=ty+(nx*c.ss+ny*c.sc)*c.dx
 x0,x1=np.sort(np.searchsorted(x,[tx,ex]))+[-1,0]
 y0,y1=np.sort(np.searchsorted(y,[ty,ey]))+[-1,0]
 step=int(np.ceil((x[1]-x[0])/max(c.dx,.0158)))
 if step<=1 or c.name not in ('stroke','dive','warm','north'):return nst
 W=x1-x0;H=y1-y0
 if x0<1 or x1>=len(x) or y0<1 or y1>=len(y):return nst
 edges[y0:y1,x0:x1]=False
 ix=np.linspace(x[x0],x[x1],W*step+1,dtype='f');iy=np.linspace(y[y0],y[y1],H*step+1,dtype='f')
 xx,yy=np.meshgrid(ix[1:-1],iy[1:-1])
 fresh=np.column_stack((xx.ravel(),yy.ravel(),np.zeros(xx.size,'f')))
 pts.append(fresh)
 grid=np.empty((len(iy),len(ix)),np.int32)
 grid[1:-1,1:-1]=nst+np.arange(xx.size,dtype=np.int32).reshape(xx.shape)
 row=(np.rint(np.arange(len(ix))/step)+x0).astype('i')
 col=(np.rint(np.arange(len(iy))/step)+y0).astype('i')
 grid[0,:]=s[y0,row];grid[-1,:]=s[y1,row];grid[:,0]=s[col,x0];grid[:,-1]=s[col,x1]
 q=np.column_stack([a.ravel() for a in [grid[:-1,:-1],grid[:-1,1:],grid[1:,1:],grid[1:,:-1]]])
 f=q[:,[0,1,2,0,2,3]].reshape(-1,3)
 use=((f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]))
 tris.append(f[use])
 return nst+len(fresh)
def watermesh(x,y,a,ns,fs,v):
 opts=controls()
 if not opts:return ns,fs,v
 extra=[];tris=[];keep=np.ones((len(y)-1,len(x)-1),bool)
 for c in opts:
  ns=refine(c,tris,(x,y),keep,a,ns,extra)
 if not extra:return ns,fs,v
 fs=fs[keep.ravel()][:,[0,1,2,0,2,3]].reshape(-1,3)
 return ns,np.vstack([fs]+tris),np.vstack([v]+extra)
def start_nodes(name):
 g=bpy.data.node_groups.new(name,'GeometryNodeTree')
 g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 g.is_modifier=True
 return g,node(g,'NodeGroupInput',-1334,811).outputs[0]
def output(g,field,x=1300,y=574):
 q=node(g,'NodeGroupOutput',x,y);connect(g,q,0,field)
 return g
def mod(o,g):
 mo=o.modifiers.new(g.name,'NODES');mo.node_group=g
def named(t,key,x,y):
 ob=node(t,'GeometryNodeInputNamedAttribute',x,y,data_type='FLOAT')
 connect(t,ob,'Name',key);return ob.outputs[0]
def store_attr(t,geo,key,value,x,y,selection=None):
 ob=node(t,'GeometryNodeStoreNamedAttribute',x,y,domain='POINT',data_type='FLOAT')
 connect(t,ob,'Geometry',geo);connect(t,ob,'Name',key)
 connect(t,ob,'Value',value)
 if selection is not None:connect(t,ob,'Selection',selection)
 return ob.outputs[0]
def xyz(t,x,y,z,a,b):
 q=node(t,'ShaderNodeCombineXYZ',a,b)
 for i,v in enumerate((x,y,z)):connect(t,q,i,v)
 return q.outputs[0]
def axes(t,p,x,y):
 q=node(t,'ShaderNodeSeparateXYZ',x,y);connect(t,q,0,p)
 return tuple(q.outputs[i] for i in range(3))
def wavechains(o):
 if 'wakes' not in sys.argv:return
 root=ROOT/'geometry'/'waves'
 data=json.loads((root/'waves.json').read_text())
 for j in range(6):
  c=SimpleNamespace(**data,sc=1.,ss=0.,root=root,whole=True,name='Moving wakes %d'%(j+1),seq='sea%d.png'%j,start=j*240,end=(j+1)*240)
  flippatch(o,c)
def flippatch(o,c):
 whole=hasattr(c,'whole')
 t,base=start_nodes('Surface • '+c.name)
 t.nodes.get('Group Input').location=(-1769,792)
 timer=node(t,'GeometryNodeInputSceneTime',-2104,40)
 frame=timer.outputs['Frame']
 clock=calc(t,'SUBTRACT',frame,c.start+1,x=-1883,y=160)
 active=calc(t,'MULTIPLY',calc(t,'GREATER_THAN',clock,-.00001 if whole else 0,x=-1698,y=905),calc(t,'LESS_THAN',clock,c.end-c.start,x=-1698,y=1134),x=-1457,y=931)
 if whole:clock=calc(t,'MULTIPLY',clock,.5,x=-1840,y=402)
 # Node graph samples a packed EXR tile atlas. Bilinear interpolation in space and time.
 pos=node(t,'GeometryNodeInputPosition',-2151,-302)
 p=vec(t,'SUBTRACT',pos,(*c.origin,0.),-1921,-321)
 nx,ny,_=c.shape;w=nx*c.dx;h=ny*c.dx
 u=vec(t,'DOT_PRODUCT',p,(c.sc/w,c.ss/w,0.),-1696,-246)
 v=vec(t,'DOT_PRODUCT',p,(-c.ss/h,c.sc/h,0.),-1696,-537)
 uv=xyz(t,u,v,0.,-1484,-353)
 center=vec(t,'ADD',uv,(-c.x0/w,-c.y0/h,0.),-1275,-390)
 inner=vec(t,'SUBTRACT',center,(.5,.5,0.),-1110,-724)
 ab=vec(t,'ABSOLUTE',inner,None,-904,-773)
 ua,va,_=axes(t,ab,-695,-775)
 distance=calc(t,'MAXIMUM',ua,va,x=-487,y=-736)
 sel=calc(t,'LESS_THAN',distance,.498,x=-279,y=-746)
 floor=calc(t,'FLOOR',clock,x=-1683,y=302)
 frac=calc(t,'FRACT',clock,x=-1175,y=546)
 data=imagefile(c.root/(c.seq if whole else 'interaction.exr'),True);data.name='Flow • '+c.name+'  | height · foam · turbulence'
 def tile(ordinal,y):
  row=calc(t,'FLOOR',calc(t,'DIVIDE',ordinal,c.cols,x=-1279,y=y),x=-1065,y=y)
  col=calc(t,'MODULO',ordinal,c.cols,x=-1080,y=y+196)
  pack=xyz(t,col,row,0.,-883,y+67)
  off=vec(t,'ADD',center,pack,-679,y+92)
  uv=vec(t,'MULTIPLY',off,(1./c.cols,1./c.rows,0.),-456,y+108)
  img=node(t,'GeometryNodeImageTexture',-254,y+126,interpolation='Linear',extension='CLIP')
  connect(t,img,'Image',data);connect(t,img,'Vector',uv)
  return img.outputs['Color']
 one=tile(floor,83)
 two=tile(calc(t,'ADD',floor,1.,x=-1474,y=-89),-384)
 by=rgb(t,'MIX',one,two,frac,-34,180)
 # A temporary vector attribute caches the six lookups and restricts them to the local patch.
 p0=node(t,'GeometryNodeStoreNamedAttribute',214,665,data_type='FLOAT_VECTOR',domain='POINT')
 connect(t,p0,0,base);connect(t,p0,'Name','surface_sample');connect(t,p0,'Value',by);connect(t,p0,'Selection',sel)
 key=node(t,'GeometryNodeInputNamedAttribute',264,37,data_type='FLOAT_VECTOR')
 connect(t,key,'Name','surface_sample')
 hh,foam,stir=axes(t,key.outputs[0],451,53)
 if whole:hh=calc(t,'MULTIPLY_ADD',hh,.1734,-.08704,x=686,y=227)
 up=xyz(t,0,0,hh,901,216)
 water=store_attr(t,p0,'wash',foam,512,664,sel)
 water=store_attr(t,water,'chop',stir,715,662,sel)
 pos=node(t,'GeometryNodeSetPosition',1100,652)
 connect(t,pos,0,water);connect(t,pos,'Offset',up);connect(t,pos,'Selection',sel)
 rm=node(t,'GeometryNodeRemoveAttribute',1303,623)
 connect(t,rm,'Geometry',pos);connect(t,rm,'Name','surface_sample')
 gate=node(t,'GeometryNodeSwitch',1509,751,input_type='GEOMETRY')
 connect(t,gate,'Switch',active);connect(t,gate,'False',base);connect(t,gate,'True',rm)
 output(t,gate,1787,751);mod(o,t)
def filmfoam(t,main,attr,where,at=-624,sub=True):
 # Fine breaking bubbles amid a glassy liquid skin. Noise follows the moving 3-D surface.
 u=noise(t,where,32.31,2.78,.712,at-472,-815)
 v=noise(t,where,114.7,2.0,.613,at-474,-1214)
 q=calc(t,'MULTIPLY_ADD',v,.625,u,x=at-206,y=-978)
 k=calc(t,'MULTIPLY_ADD',q,1.93,-.831,x=at-9,y=-973)
 a=calc(t,'MULTIPLY',k,attr,x=at+188,y=-862)
 a=calc(t,'MINIMUM',a,.93 if sub else .74,x=at+381,y=-838)
 grain=bump(t,v,.00253,.51,at-42,-1391)
 b=bsdf(t,(.691,.841,.884),.352,normal=grain,coat=.12,emit=(.714,.906,.938),power=.197,x=at+226,y=-1133)
 return mix(t,a,main,b,at+612,-881)
@lru_cache(None)
def skin_mat():
 m,t=mat('White water • aerated glass','#b3d8dc')
 geo=node(t,'ShaderNodeNewGeometry',-1530,141)
 p=geo.outputs['Position']
 small=noise(t,p,61.,2.87,.632,-1091,-196)
 normal=bump(t,small,.0088,.437,-568,-150)
 gl=color_shader(t,'Glass',(.969,.996,.999),-225,190)
 connect(t,gl,'Roughness',.088);connect(t,gl,'IOR',1.334);connect(t,gl,'Normal',normal)
 attr=node(t,'ShaderNodeAttribute',-1019,376,attribute_name='entrained')
 value=calc(t,'MULTIPLY_ADD',attr.outputs['Fac'],.737,.095,x=-194,y=-530)
 foam=filmfoam(t,gl,value,p,-451,False)
 tr=color_shader(t,'Transparent',(.669,.789,.884),179,29)
 sh=node(t,'ShaderNodeLightPath',-31,315)
 a=node(t,'ShaderNodeAttribute',-78,-426,attribute_name='skimming')
 z=ramp(t,a.outputs['Fac'],[(0.,.0),(.293,.264),(.876,1.)],229,-345)
 edge=color_shader(t,'Transparent',(1.,1.,1.),431,-427)
 skin=mix(t,z,edge,foam,689,-96)
 finish(t,mix(t,sh.outputs['Is Shadow Ray'],skin,tr,916,165),x=1194)
 m.cycles.emission_sampling='NONE'
 return m
@lru_cache(None)
def beads():
 m,t=mat('Sea spray • fine droplets','#d2ebef')
 tr=color_shader(t,'Transparent',(.833,.952,.971),-5,172)
 p=bsdf(t,(.67,.809,.846),.181,coat=.382,emit=(.73,.843,1.),power=.337,x=-232,y=-1)
 p.inputs['Transmission Weight'].default_value=.414
 p.inputs['IOR'].default_value=1.333
 light=node(t,'ShaderNodeLightPath',-215,427)
 finish(t,mix(t,light.outputs['Is Shadow Ray'],p,tr,332,198))
 m.cycles.emission_sampling='NONE'
 return m
@lru_cache(None)
def pearls():
 t,base=start_nodes('Liquid • droplet radii')
 p=node(t,'GeometryNodeMeshToPoints',-538,536)
 connect(t,p,'Mesh',base);connect(t,p,'Radius',named(t,'bead',-838,217))
 sm=node(t,'GeometryNodeSetMaterial',-266,566)
 connect(t,sm,0,p);connect(t,sm,'Material',beads())
 return output(t,sm,12,566)
def point_attr(o,key,values):
 a=o.data.attributes.new(key,'FLOAT','POINT')
 a.data.foreach_set('value',np.ascontiguousarray(values,dtype='f'))
def timed(o,f,p,u):
 # The reconstructed topology changes every frame. A keyed shape pair gives
 # the renderer the measured velocity for subframe sampling and motion blur.
 k=f+1
 if len(p):
  o.shape_key_add(name='Surface')
  fast=o.shape_key_add(name='Flow',from_mix=False);fast.slider_min=-1.
  fast.data.foreach_set('co',np.float32(p+u/24.).ravel())
  animate(o.data.shape_keys,'key_blocks["Flow"].value',[k-1,k+1],[-1.,1.])
 for prop in ['hide_render','hide_viewport']:
  animate(o,prop,[k-1,k-.49,k+.51],[1,0,1],mode='CONSTANT')
def new_mesh(name,points,tri,mat,col):
 if len(tri):
  return fastmesh(name,points,tri,sms=True,mat=[mat],co=col)
 me=bpy.data.meshes.new(name)
 me.vertices.add(len(points));me.vertices.foreach_set('co',np.float32(points).ravel())
 me.materials.append(mat);me.update()
 return obj(name,me,col)
def place(ob,c):
 ob.location=(*c.origin,0)
 ob.rotation_euler.z=c.angle
def skins(c):
 col=SURF+' • '+c.name
 spray=np.load(c.root/'spray.npy')
 cnt=0
 for f in range(c.start,c.end+1):
  d=np.load(c.root/('skin%04d.npz'%f))
  p=d['p'];tri=d['tri'];u=d['vel']
  tail=np.clip((c.end-f)*.128,0.,1.)
  if tail==0:continue
  if len(tri):
   # Small, very high airborne fragments are assigned to the spray system.
   n='Sheet • %s   %04d'%(c.name,f+1)
   if tail<1.:p[:,2]=p[:,2]*tail-(1.-tail)*.21
   ob=new_mesh(n,p,tri,skin_mat(),col)
   place(ob,c);point_attr(ob,'entrained',d['foam']*tail)
   point_attr(ob,'skimming',np.clip((p[:,2]+.002)/max(c.dx*3.61,.077),0.,1.))
   timed(ob,f,p,u)
  bub=d['bub']
  t=f/24.-spray[:,7]
  q=(t>=-.004)&(t<1.27)
  if not q.any() and not len(bub):continue
  t=t[q,None];sp=spray[q];drag=sp[:,8,None]
  travel=(1.-np.exp(-drag*t))/drag
  grav=9.81/drag
  p=sp[:,:3]+sp[:,3:6]*travel
  u=sp[:,3:6]*np.exp(-drag*t)
  p[:,2]-=(grav*(t-travel))[:,0]
  u[:,2]-=9.81*travel[:,0]
  keep=(p[:,2]>-.041)&(p[:,2]<2.691)
  p=np.concatenate([p[keep],bub[:,:3]])
  u=np.concatenate([u[keep],bub[:,3:6]])
  radius=np.r_[sp[keep,6],bub[:,6]*.786]*tail
  if not len(p):continue
  n='Drops and bubbles • %s   %04d'%(c.name,f+1)
  ob=new_mesh(n,p,(),beads(),col)
  place(ob,c);point_attr(ob,'bead',radius)
  timed(ob,f,p,u);mod(ob,pearls());cnt+=len(p)
 log('%s • %d fragments'%(c.name,cnt))
def apply(o):
 wavechains(o)
 for c in controls():
  flippatch(o,c)
  if 'nojet' not in sys.argv:skins(c)
