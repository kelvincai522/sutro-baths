"""Water and stone at the southern foot of the sea wall. All transforms in metres."""
from outcrop import *
from hashlib import sha256
import clearstrand as strand,harbour,flipbook,frothcloud,breccia,runoff
PATH=HERE/'revet'
ROOTS=PATH/'lace'
BOOK=ROOTS/'maps'
WALL0='Footings and breakwaters • blocks'
MASK='Pieces inside the foot of the wall'
AREA='Water coming through the stones'
JET='Short sprays • at Flag Rock'
WET='Waterline • recession between stones'
def plates(key):return json.loads((BOOK/(key+'.json')).read_text())
def name(k):return 'Pocket water • '+k['name']
def riprap(o):
 data=np.load(PATH/'placement.npz')
 prev=breccia._field(o.data)
 future=[data[k] for k in ('xyz','index','scale','angles')]
 content=[np.concatenate([a,b]) for a,b in zip(prev,future)]
 assert len(future[0])==len(np.load(PATH/'placement.npz')['index'])
 breccia._write(o.data,content)
 o['Below high water']=len(future[0])
def cut(o,label,holes):
 mesh=o.data
 count=len(mesh.polygons)
 mask=mesh.attributes.get(label)
 fresh=mask is None
 numbers=np.zeros(count,bool)
 if fresh:mask=mesh.attributes.new(name=label,type='BOOLEAN',domain='FACE')
 else:mask.data.foreach_get('value',numbers)
 numbers[holes]=True
 mask.data.foreach_set('value',numbers)
 if fresh:
  t=bpy.data.node_groups.new('Return of the second breaker','GeometryNodeTree')
  t.interface.new_socket(name='Other waves',in_out='INPUT',socket_type='NodeSocketGeometry')
  t.interface.new_socket(name='Margin of the wet sand',in_out='OUTPUT',socket_type='NodeSocketGeometry')
  a=node(t,'NodeGroupInput',-582,592)
  flag=node(t,'GeometryNodeInputNamedAttribute',-572,146,data_type='BOOLEAN')
  connect(t,flag,'Name',label)
  cut=node(t,'GeometryNodeDeleteGeometry',-271,566,domain='FACE',mode='ONLY_FACE')
  connect(t,cut,'Geometry',a)
  connect(t,cut,'Selection',flag)
  connect(t,node(t,'NodeGroupOutput',19,623),0,cut)
  o.modifiers.new('Inside the wall','NODES').node_group=t
def plate(o,k):
 first=flipbook.A
 info=plates(k)
 try:
  flipbook.A=BOOK
  flipbook.animated(o,'spray' if k=='collapse' else 'surge',info)
 finally:flipbook.A=first
 for q in info:
  tex=imagefile(BOOK/q['file'],True)
  tex.name=name(q)
  tex['Purpose']='Surface and foam at the revetment' if k=='south' else 'Airborne fragments with signed radii'
 return o
def salt(o):
 # Set pressure field on a separate piece of the sea surface. The
 # parent grid controls all boundary positions, down to the last bit.
 area=np.load(BOOK/'shell.npz')
 mat=o.data.materials[0]
 sea=fastmesh(AREA,area['p'],area['faces'],sms=True,mat=[mat],co=SEA)
 attr(sea.data,'Shore datum','FLOAT',area['bed'])
 attr(sea.data,'At the strand','FLOAT',area['area'])
 colour=np.empty(harbour.load(1).shape[:2],'f')
 scene.objects[strand.DEEP].data.attributes['Water colour'].data.foreach_get('value',colour.ravel())
 w,h=int(area['w']),int(area['h'])
 u=np.arange(w)/3.+int(area['ix']);v=np.arange(h)/3.+int(area['iy'])
 i,j=np.meshgrid(np.int32(u),np.int32(v))
 s,r=np.meshgrid(u-np.floor(u),v-np.floor(v))
 q=(colour[j,i]*(1.-s)+colour[j,i+1]*s)*(1.-r)+(colour[j+1,i]*(1.-s)+colour[j+1,i+1]*s)*r
 attr(sea.data,'Water colour','FLOAT',q.ravel())
 init=np.load(ROOTS/'sea'/'r+001.npy').astype('f')
 attr(sea.data,harbour.KEY,'FLOAT_VECTOR',init[:,:,1:4].reshape(-1,3))
 plate(sea,'south')
 sea['Source']='A local 6.325 cm grid, 22 finite-volume updates per frame, with reversible storage on the flanks of the broken rock.'
 sea['Boundary']='Open water and the wet sand to the south are sampled on their original grids.'
 return sea
def load_jet(f):
 a=np.load(ROOTS/'sea'/('p%+04d.npy'%f)).reshape(-1,4)
 a[:,3]-=.5
 return a
def cloud():
 fetch=frothcloud.data
 try:
  frothcloud.data=load_jet
  o=frothcloud.model(.502,.773)
 finally:frothcloud.data=fetch
 o.data.name=o.name=JET
 plate(o,'collapse')
 o['Ballistics']='Deflected at contact. Short ballistic segments include gravity, air drag and light wind.'
 return o
def wetland():
 images=[]
 for stat in plates('flushing'):
  tex=imagefile(BOOK/stat['file'],True)
  tex.name=name(stat)
  tex.alpha_mode='CHANNEL_PACKED'
  tex.use_half_precision=True
  tex['Channels']='Recent wave elevation, local level, fresh air and water remaining in the stone.'
  images.append(tex)
 ports=[('Stone','Color'),('Roughness','Float'),('Coat','Float')]
 t=runoff._group(WET,'ShaderNodeTree',ports,ports)
 g=node(t,'ShaderNodeNewGeometry',-8420,1448)
 pos=g.outputs['Position']
 x,y,z=split(t,pos,-3243,2674)
 area=np.load(BOOK/'shell.npz')
 p0=(float(area['x'][96])-.031625,float(area['y'][147])-.031625,0.)
 end=vec(t,'SUBTRACT',pos,p0,-8119,1592)
 c=vec(t,'MULTIPLY',end,(1./(460.*.06325),1./(117.*.06325),0.),-7810,1524)
 q=vec(t,'ABSOLUTE',vec(t,'SUBTRACT',c,(.5,.5,0.),-7502,1285),None,-7198,1314)
 a,b,_=split(t,q,-6854,1277)
 r=calc(t,'MAXIMUM',a,b,x=-6582,y=1292)
 edge=smooth(t,r,.493,.377,0.,1.,-3791,2378)
 clock=runoff._ticks(t,-8196,634)
 fr=calc(t,'ADD',clock,2.,x=-7972,y=614)
 i=calc(t,'FLOOR',fr,x=-7642,y=619)
 u=calc(t,'FRACT',fr,x=-7641,y=382)
 k=calc(t,'ADD',i,1.,x=-7234,y=612)
 flow1,a1=strand.sample(t,c,i,images,1361)
 flow2,a2=strand.sample(t,c,k,images,-291)
 field=rgb(t,'MIX',flow1,flow2,u,-3054,1393)
 high,level,white=split(t,field,-2795,1219)
 da=calc(t,'SUBTRACT',a2,a1,x=-2765,y=465)
 damp=calc(t,'MULTIPLY_ADD',u,da,a1,x=-2481,y=412)
 # Partly smooth the contact at the jagged edges of overlapping
 # scans. Each exposed face catches its own small moving highlights.
 stretch=vec(t,'MULTIPLY',pos,(2.27,2.27,.442),-6487,3145)
 smear=noise(t,stretch,2.041,3.614,.675,-5747,3196)
 grooves=calc(t,'MULTIPLY_ADD',smear,.286,-.144,x=-3930,y=3026)
 retained=calc(t,'ADD',high,grooves,x=-2450,y=2524)
 margin=calc(t,'SUBTRACT',retained,z,x=-2186,y=2463)
 w=smooth(t,margin,-.172,.08,.0,1.,-1983,2318)
 a=calc(t,'MULTIPLY_ADD',damp,.435,.545,x=-2219,y=1522)
 c=calc(t,'MULTIPLY',w,a,x=-1652,y=2060)
 wet=calc(t,'MULTIPLY',edge,c,x=-1439,y=2089)
 # Clinging foam on recently struck plunging faces decays quickly.
 film=calc(t,'SUBTRACT',level,z,x=-2074,y=1298)
 skin=smooth(t,film,-.148,.027,.0,.418,-1719,1419)
 salt=calc(t,'MULTIPLY',skin,white,x=-1323,y=1406)
 brine=calc(t,'MULTIPLY',wet,salt,x=-1139,y=1543)
 inp=runoff._input(t,-1229,2671)
 dark=rgb(t,'MULTIPLY',inp.outputs['Stone'],(.466,.551,.618),wet,-961,2461)
 albedo=rgb(t,'MIX',dark,(.393,.483,.492),brine,-718,2622)
 factor=calc(t,'MULTIPLY_ADD',wet,-.277,1.,x=-845,y=2180)
 rough=calc(t,'MULTIPLY',factor,inp.outputs['Roughness'],x=-567,y=2098)
 coat=calc(t,'MULTIPLY_ADD',wet,.124,inp.outputs['Coat'],x=-667,y=1785)
 out=runoff._output(t,-207,2439)
 for i,v in enumerate((albedo,rough,coat)):connect(t,out,i,v)
 assert all(l.is_valid for l in t.links)
 return t
def apron(sc):
 # Around the large, nearly immobile rocks on the wave-cut bench
 # the finer part of the sediment washes out twice a day.
 o=sc.objects['Point Lobos • the lee of the headland']
 mesh=o.data
 co=np.empty((len(mesh.vertices),3),'f')
 mesh.vertices.foreach_get("co",co.ravel())
 x,y,z=co.T
 k=ease(x,-63.6,-60.74)*ease(x,-35.6,-39.8)*ease(y,-30.36,-28.75)*ease(y,-24.6,-26.63)*ease(z,-.317,.164)*ease(z,2.68,1.58)
 d=mesh.attributes['Along the tide'].data
 d.foreach_get("vector",co.ravel())
 n=int(np.sum(k>.72))
 assert n>18,n
 co[:,0]*=1.-.819*k
 co[:,2]*=1.-.094*k
 d.foreach_set("vector",co.ravel())
 o["Scoured bed"]=n
 mesh.update()
def install(sc,rocks=True):
 p=np.load(BOOK/'shell.npz')
 if rocks:riprap(sc.objects[WALL0])
 cut(sc.objects[strand.DEEP],strand.MASK,p['old'])
 cut(sc.objects[strand.SURF],MASK,p['first'])
 a=salt(sc.objects[strand.SURF]);b=cloud()
 if rocks:
  apron(sc)
  group=wetland()
  mats=runoff._rock_materials(sc)
  for mat0 in mats:runoff._dampen(mat0,group)
 a['Wet flank']='Wave shadow, contact and film on the southwest blocks at Flag Rock.'
 return (len(a.data.vertices),len(b.data.vertices))
def verify(sc,packed=True):
 assert sc.objects['Point Lobos • the lee of the headland']['Scoured bed']>18
 assert sc.objects[WALL0]['Below high water']==len(np.load(PATH/'placement.npz')['index'])
 assert len(sc.objects[AREA].data.vertices)==628*307
 assert len(sc.objects[JET].data.vertices)==np.prod(plates('collapse')[0]['shape'])
 for k in ('south','collapse','flushing'):
  for v in plates(k):
   im=bpy.data.images[name(v)]
   assert im.alpha_mode=='CHANNEL_PACKED' and im.colorspace_settings.name=='Non-Color'
   assert im.users>=1
   if packed:assert im.packed_file and im.packed_file.size==v['size'] and sha256(im.packed_file.data).hexdigest()==v['sha256']
 assert all(l.is_valid for l in bpy.data.node_groups[WET].links)
 for label in [AREA,JET,strand.SURF]:
  assert all(l.is_valid for m in sc.objects[label].modifiers if m.type=='NODES' for l in m.node_group.links)
 return True
def compare(sc,f):
 dg=bpy.context.evaluated_depsgraph_get()
 surf=sc.objects[AREA].evaluated_get(dg).data
 wanted=np.load(ROOTS/'sea'/('r%+04d.npy'%f)).astype('f').reshape(-1,4)
 actual=np.empty((len(surf.vertices),3),'f')
 surf.vertices.foreach_get('co',actual.ravel())
 dz=np.abs(actual[:,2]-wanted[:,0]).max()
 surf.attributes[harbour.KEY].data.foreach_get('vector',actual.ravel())
 error=np.abs(actual-wanted[:,1:]).max()
 assert max(dz,error)<.0036,(f,dz,error)
 return [float(dz),float(error)]
