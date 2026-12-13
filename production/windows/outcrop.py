"""Materials and survey meshes for the Point Lobos coast.
Lengths are in the metre grid of the 2023 survey. Water datum 1.03 m.
"""
from finishes import *
import json
HERE=Path(__file__).resolve().parent
GROUND=HERE/'ground'/'model'
SOURCE=ASSETS/'ph'
WALL='02   The old breakwaters'
COAST='01   Point Lobos'
SEA='03   The Pacific'
DAY='00   Afternoon light'
BP=GROUND/'scans'
LIGHT='kloofendal_28d_misty_puresky.hdr'
FRAMEEND=288
AXIS=V((-1.,-.535,.702)).normalized()
def attr(mesh,label,kind,array,where='POINT'):
 key=mesh.attributes.new(label,kind,where)
 key.data.foreach_set('vector' if kind=='FLOAT_VECTOR' else 'value',np.ascontiguousarray(array,'i' if kind=='INT' else 'f').ravel())
 return key
def split(t,a,x=-1700,y=-150):
 n=node(t,'ShaderNodeSeparateXYZ',x,y)
 connect(t,n,0,a)
 return n.outputs[0],n.outputs[1],n.outputs[2]
def blend(t,a,b,u,x,y):
 return calc(t,'MULTIPLY_ADD',u,b-a,a,x,y)
def geom(t):
 g=node(t,'ShaderNodeNewGeometry',-3501,252)
 return g.outputs['Position'],g.outputs['Normal']
def smooth(t,v,x1,x2,y1=0.,y2=1.,x=-1954,y=329):
 n=node(t,'ShaderNodeMapRange',x,y,interpolation_type='SMOOTHSTEP')
 for i,a in enumerate([v,x1,x2,y1,y2]):connect(t,n,i,a)
 return n.outputs[0]
def maps(t,name,v,scale,x,y,rough=False,relief=True):
 p=vec(t,'SCALE',v,1./scale,x,y)
 def get(k,nd):
  a=tex(t,SOURCE/(name+'_'+k+'.jpg'),p,True,k!='Diffuse',x+206,y-nd*332)
  a.projection_blend=.215
  return a.outputs[0]
 d=get('Diffuse',0)
 h=get('Displacement',1) if relief else d
 r=get('Rough',2) if rough else None
 return d,h,r
def damp(t,v,jitter=.463,seam=2.34,x=-1484,y=-330):
 z=split(t,v,x-619,y-231)[2]
 field=noise(t,v,2.78,4.1,.643,x-633,y+125)
 h=calc(t,'MULTIPLY_ADD',field,jitter,z,x-401,y+147)
 return smooth(t,h,seam+.61*jitter,seam+.41*jitter-.356,x=x-182,y=y+125)
def mass(flag=False):
 m,t=mat('Flag Rock • fractured crown' if flag else 'Coastal strata • sand beach and returning faces','#635e54')
 v,n=geom(t)
 off=noise(t,v,.18,4.56,.558,-3290,362)
 cutoff=calc(t,'MULTIPLY',off,.74,x=-2871,y=412)
 low=noise(t,v,.032,3.76,.71,-3285,817)
 spread=calc(t,'MULTIPLY_ADD',low,.504,cutoff,x=-2547,y=704)
 veil=smooth(t,spread,.472,.797,x=-2333,y=679)
 # Use a second scan obliquely, across the larger joint planes.
 offset=vec(t,'SCALE',off.outputs[1],1.28,-3125,-206)
 p=vec(t,'ADD',v,offset,-2866,-137)
 k=node(t,'ShaderNodeVectorRotate',-2640,-148,rotation_type='EULER_XYZ')
 connect(t,k,0,p);connect(t,k,'Rotation',(-.323,.791,.148))
 d,h,r=maps(t,'rock_face_04',v,4.63 if flag else 6.78,-2714,1538,True)
 d2,h2,r2=maps(t,'rock_face_03',k,8.37 if flag else 11.59,-2377,153,False)
 c1=rgb(t,'MULTIPLY',d,(.846,.958,1.17),1.,-2012,1570)
 c2=rgb(t,'MULTIPLY',d2,(.382,.534,.758),1.,-1914,918)
 c=rgb(t,'MIX',c1,c2,veil,-1683,1491)
 a=rgb(t,'MIX',h,h2,veil,-1634,930)
 patch=rgb(t,'MULTIPLY',c,ramp(t,off,[(.22,(.485,.475,.512)),(.415,(.764,.813,.892)),(.568,(.991,1.071,1.09)),(.754,(1.604,1.53,1.34))],-1760,443,'B_SPLINE'),1.,-1381,1478)
 shade=node(t,'ShaderNodeAttribute',-2351,-713,attribute_name='Along the tide')
 sand,grass,luma=split(t,shade.outputs['Vector'],-2086,-757)
 wet=damp(t,v,.961,2.65,-1125,-165)
 # Bedding material on beaches, oxidized lichen above the splash zone.
 if not flag:
  c3,h3,_=maps(t,'coast_sand_02',v,14.33,-3081,-751)
  c5,h5,_=maps(t,'damp_beach_sand_02',k,5.834,-2567,-1557)
  strand=rgb(t,'MIX',c3,c5,off,-1840,-872)
  grains=rgb(t,'MIX',h3,h5,off,-1668,-1234)
  ochre=rgb(t,'MULTIPLY',strand,(1.341,1.365,1.369),1.,-1587,-929)
  c4,_,_=maps(t,'coast_land_rocks_01',v,22.73,-2263,-2467,relief=False)
  ht=rgb(t,'MULTIPLY',c4,(.553,.691,.603),1.,-1793,-2015)
  valley=noise(t,v,.079,5.642,.631,-1814,-2475)
  fall=ramp(t,valley,[(.223,(.287,.354,.328)),(.438,(.513,.648,.544)),(.526,(.869,.794,.613)),(.642,(1.163,1.037,.913)),(.828,(1.987,1.796,1.43))],-1548,-2311)
  heath=rgb(t,'MULTIPLY',ht,fall,1.,-1309,-2017)
  patch=rgb(t,'MIX',patch,ochre,sand,-1074,1502)
  patch=rgb(t,'MIX',patch,heath,grass,-838,1485)
  a=rgb(t,'MIX',a,grains,sand,-1303,967)
 base=rgb(t,'MULTIPLY',patch,luma,1.,-568,1483)
 skin=rgb(t,'MULTIPLY',base,(.282,.331,.364),wet,-258,1498)
 spec=calc(t,'MULTIPLY_ADD',r,.428,.396,x=-890,y=939)
 rough=calc(t,'MULTIPLY_ADD',wet,-.216,spec,x=-510,y=1013)
 film=blend(t,.012,.188,wet,-463,148)
 if not flag:
  # A specular veil of fresh seawater lies over the darker sand. This
  # falls away at the highest runup and across the drains left by the ebb.
  strand=damp(t,v,.174,1.778,-1289,-2407)
  soaked=calc(t,'MULTIPLY',strand,sand,x=-964,y=-2357)
  ripple=noise(t,v,2.069,3.872,.641,-1383,-3024)
  edge=smooth(t,ripple,.278,.836,.417,1.,-1016,-3004)
  satin=calc(t,'MULTIPLY',soaked,edge,x=-694,y=-2311)
  film=calc(t,'MULTIPLY_ADD',satin,.711,film,x=-417,y=-2245)
  rough=calc(t,'MULTIPLY_ADD',satin,-.195,rough,x=-537,y=-3167)
  skin=rgb(t,'MULTIPLY',skin,(1.228,1.112,1.094),sand,-330,1991)
 v1=bump(t,a,.146 if flag else .129,.843,-478,673)
 rips=noise(t,v,5.311,4.371,.571,-576,-518)
 v1=bump(t,rips,.018 if flag else .011,.759,-326,-731,v1)
 dp=noise(t,v,49.3,2.18,.579,-480,-223)
 v2=bump(t,dp,.0032,.22,-217,518,v1)
 s=bsdf(t,skin,rough,normal=v2,spec=.413,coat=film,x=101,y=1395)
 connect(t,s,'Coat Roughness',.279 if flag else calc(t,'MULTIPLY_ADD',satin,-.197,.279,x=-117,y=-2665))
 finish(t,s,x=481,y=1413)
 return m
def sat(q):return np.clip(q,0.,1.)
def ease(q,a,b):
 v=sat((q-a)/(b-a));return v*v*(3.-2.*v)
def side(v,reflect,flag):
 x,y,z=v.T
 q=ease(x,-91.,-70.)*ease(x,-9.,-20.)
 strand=ease(y,-54.,-37.)*ease(y,-21.,-32.)*q
 up=ease(z,3.58,1.76)
 beach_south=strand*up
 beach_north=ease(x,-63.,-32.)*ease(x,-13.26,-18.)*ease(y,-16.,-11.)*ease(y,93.,81.)*up
 sand=np.maximum(beach_south,beach_north)
 if flag:sand*=0.
 grass=(ease(x,6.,37.)*ease(y,62.,114.)+ease(x,58.,74.)+ease(y,159.,212.)*ease(x,-35.,14.))*ease(z,10.,24.)
 if flag:grass*=0.
 luma=.732+.742*ease(reflect,.162,.945)+.463*ease(z,2.17,7.648)
 luma*=1.-.288*sat(sand)
 return np.column_stack((sat(sand),sat(grass),np.clip(luma,.512,1.593)))
def luminous(t,c,x=0,y=0):
 n=node(t,'ShaderNodeEmission',x,y);connect(t,n,0,c);return n
def marin():
 # Haze through the strait. The further the ridge, the more the intervening
 # marine layer veils its shaded face. Terrain includes curvature falloff.
 m,t=mat('Across the strait • marine layer','#687782')
 v,n=geom(t)
 geo=node(t,'ShaderNodeCameraData',-2133,395)
 l=geo.outputs['View Distance']
 radius=calc(t,'MULTIPLY',l,-.0001083,x=-1615,y=501)
 tr=calc(t,'EXPONENT',radius,x=-1312,y=501)
 z=split(t,v,-1386,216)[2]
 shade=smooth(t,z,-20.,488.,1.,.813,-892,132)
 fog=rgb(t,'MULTIPLY',(.708,.847,1.047),shade,1.,-598,138)
 noise0=noise(t,v,.004,3.16,.66,-809,-374)
 soft=rgb(t,'MIX',(.099,.151,.212),(.226,.284,.291),noise0,-709,-620)
 q=vec(t,'DOT_PRODUCT',n,(-.771,-.383,.508),-1244,-836)
 slope=smooth(t,q,-.17,.683,.283,1.65,-936,-851)
 hill=rgb(t,'MULTIPLY',soft,slope,1.,-372,-533)
 coast=rgb(t,'MIX',hill,(.217,.277,.296),.309,-390,-190)
 col=rgb(t,'MIX',fog,coast,tr,-115,314)
 finish(t,luminous(t,col))
 data=np.load(GROUND/'marin.npz')
 o=fastmesh('Far shore • Marin and Tamalpais',data['v'],data['f'],sms=True,mat=[m],co=COAST)
 o.visible_diffuse=False;o.visible_shadow=False
 return o
def rocks():
 for label,flag,name in [('point_lobos',False,'Point Lobos • the lee of the headland'),('flag_rock',True,'Flag Rock • the undercut edge')]:
  d=np.load(GROUND/(label+'.npz'))
  v=d['v']
  o=fastmesh(name,v,d['f'],sms=True,mat=[mass(flag)],co=COAST)
  attr(o.data,'Along the tide','FLOAT_VECTOR',side(v,d['reflect'],flag))
  o['Survey grid']='UTM 10N offset by 542800 m east and 4181500 m north. Vertical datum NAVD88.'
  log(f'{name}  {len(v):,} points')
 marin()
@lru_cache(None)
def scanned(name):
 moss='moss' in name
 brown='namaqualand' in name
 leaf=name.startswith(('shrub','grass','wild_rooibos'))
 tint=(.592,.692,.599) if moss else (.456,.605,.793) if brown else (1.945,2.457,2.769) if name in ('rock_07','rock_09') else (.931,1.,1.07)
 if name.startswith('coast'):tint=(.561,.672,.851)
 if leaf:tint=(.819,.698,.503) if 'shrub' in name else (.795,.799,.717)
 if 'cliff' in name:tint=(.588,.751,.913) if 'namaq' in name else (.781,.833,.951)
 m,t=mat('Revetment • '+name,'#646253')
 v,n=geom(t)
 uv=node(t,'ShaderNodeTexCoord',-2444,1034).outputs['UV']
 path=ASSETS/'scans'/name
 def a(part,y):
  p=next(path.glob(name+'_'+part+'_*.*'))
  return tex(t,p,uv,data=part!='diff',x=-1975,y=y)
 base=a('diff',1268)
 dry=a('dry_diff',1691) if name.startswith('grass') else None
 if moss:
  ao=1.;r=a('rough',928)
 else:
  arm=a('arm',928)
  ao,r,mt=split(t,arm,-1612,847)
 normal0=a('nor_gl',427)
 nn=node(t,'ShaderNodeNormalMap',-1214,453)
 connect(t,nn,'Color',normal0);connect(t,nn,'Strength',.841)
 detail=nn.outputs[0]
 pigment=rgb(t,'MIX',base,dry,.571,-1791,1597) if dry is not None else base
 faded=rgb(t,'MULTIPLY',pigment,tint,1.,-1563,1325)
 y=node(t,'ShaderNodeRGBToBW',-1289,1248)
 connect(t,y,0,faded)
 faded=rgb(t,'MIX',faded,y,.116 if leaf else .456,-965,1273)
 occ=blend(t,.681,1.,ao,-1292,905)
 seed=node(t,'ShaderNodeObjectInfo',-1240,-129)
 tone=blend(t,.851,1.182,seed.outputs['Random'],-1027,-144)
 occ=calc(t,'MULTIPLY',occ,tone,x=-818,y=855)
 patch=rgb(t,'MULTIPLY',faded,occ,1.,-643,1269)
 if not leaf:
  wet=damp(t,v,1.054,2.618,-895,-786)
  patch=rgb(t,'MULTIPLY',patch,(.318,.421,.436),wet,-391,1238)
  # Persistently wet shelf outcrops and isolated stones are darker than
  # the boulders on the beach. Darken below the salt rim of the outer reef.
  north=split(t,v,-1673,-1311)[1]
  outer=smooth(t,north,302.,312.,0.,.851,-1297,-1597)
  patch=rgb(t,'MULTIPLY',patch,(.193,.219,.246),outer,-354,1811)
  sheen=blend(t,.013,.389,wet,-376,-515)
  rough=calc(t,'MULTIPLY_ADD',r,.428,.411,x=-612,y=536)
  rough=calc(t,'MULTIPLY_ADD',wet,-.373,rough,x=-328,y=565)
  a0=bsdf(t,patch,rough,normal=detail,coat=sheen,spec=.413,x=123,y=1225)
  connect(t,a0,'Coat Roughness',.176)
 else:
  bark=bsdf(t,patch,.478,normal=detail,spec=.269)
  glow=color_shader(t,'Translucent',patch,128,-186)
  tree=mix(t,.237,bark,glow)
  air=color_shader(t,'Transparent',(1.,)*3,-11,-373)
  mask=a('alpha',442)
  mask.location=(-632,-741)
  f=smooth(t,mask,.313,.695,x=-369,y=-686)
  a0=mix(t,f,air,tree,663,644)
 finish(t,a0,x=975,y=1011)
 return m
def instance_field(key,label,collection):
 d=np.load(BP/(key+'.npz'))
 names=d['names'].tolist()
 co=bpy.data.collections.new('Specimens • '+key)
 lib=json.loads((GROUND/'library.json').read_text())
 bank={u[0]:a['name'] for a in lib.values() for u in a['levels']}
 for idx,stem in enumerate(names):
  q=np.load(BP/(stem+'.npz'))
  v=q['v'];f=q['f'];uv=q['uv']
  # Ease the exposed edges of open rock scans into the shoulder.
  if key in ('breaks','laid'):
   scale=2.*v/np.maximum(np.ptp(v,axis=0),.0001)
   x,y,z=scale.T
   tuck=ease(np.abs(x+.024*np.sin(v[:,2]*.96)),.58,.994)
   outer=ease(np.abs(z),.811,.997)
   q0=v.copy()
   if stem.startswith(('coastal_cliff','namaqualand_cliff')):
    q0[:,1]+=(.29*tuck+.237*outer+.075*tuck*outer)*np.ptp(v[:,1])
    q0[:,2]-=(.107*tuck+.065*outer)*np.ptp(v[:,2])
    q0[:,2]+=.102*np.sin(.41*v[:,0]-.861*v[:,2])+.032*np.sin(2.47*v[:,2]+1.46*v[:,0])
   else:
    q0[:,2]-=(.261*tuck+.291*ease(np.abs(y),.56,.989))*np.ptp(v[:,2])
   v=q0
  name=bank[stem]
  material=scanned(name)
  o=fastmesh(f'{key[:2]} {idx:03d} • '+stem,v,f,sms=True,uv=uv[f.ravel()],mat=[material],co=co)
  o.data.normals_split_custom_set_from_vertices(q['n'])
 vertices=d['v']; mesh=bpy.data.meshes.new(label);mesh.vertices.add(len(vertices))
 mesh.vertices.foreach_set('co',vertices.ravel());mesh.update()
 for k,kind,w in [('Stone','INT','index'),('Aspect','FLOAT_VECTOR','scale'),('Inclination','FLOAT_VECTOR','r')]:attr(mesh,k,kind,d[w])
 o=obj(label,mesh,collection)
 group=bpy.data.node_groups.new('Placement • '+key,'GeometryNodeTree')
 group.interface.new_socket(name='Sites',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Instances',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 inp=node(group,'NodeGroupInput',-733,833)
 out=node(group,'NodeGroupOutput',326,661)
 info=node(group,'GeometryNodeCollectionInfo',-688,655)
 connect(group,info,'Collection',co);connect(group,info,'Separate Children',True)
 stock=node(group,'GeometryNodeInstanceOnPoints',-63,714)
 connect(group,stock,'Points',inp);connect(group,stock,'Instance',info)
 connect(group,stock,'Pick Instance',True)
 for field,typ,i,y in [('Stone','INT','Instance Index',319),('Inclination','FLOAT_VECTOR','Rotation',82),('Aspect','FLOAT_VECTOR','Scale',-156)]:
  prop=node(group,'GeometryNodeInputNamedAttribute',-413,y,data_type=typ)
  connect(group,prop,'Name',field);connect(group,stock,i,prop.outputs['Attribute'])
 connect(group,out,0,stock)
 modifier=o.modifiers.new('Settle into slope','NODES');modifier.node_group=group
 assert all(k.is_valid for k in group.links)
 log(f'{label}  {len(vertices):,} locations and {len(names):,} library scans')
 o['Source']='Poly Haven, CC0. '+', '.join(sorted(set(bank[k] for k in names)))
 return o
def armouring():
 instance_field('set_rocks','Footings and breakwaters • blocks',WALL)
 instance_field('shoulders','Slabs along the top of the sea wall',WALL)

def stacks():
 instance_field('laid','Fractures • the overhangs and wave works',COAST)
 instance_field('skerries','North of the point • the offshore blocks',COAST)
 instance_field('worn','Scree • blocks at the foot of the cliff',COAST)
 instance_field('pruned','Sea grass and coastal scrub',COAST)
 instance_field('recessed','Southward spur • seams of detritus',COAST)
