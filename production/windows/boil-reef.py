"""Native geometry and materials of the western ocean at Point Lobos."""
from outcrop import *
S0=HERE/'ground'/'reef'
A=S0/'sheet'
KEY='White water'
def seconds(t,x,y):
 n=node(t,'ShaderNodeValue',x,y)
 n.label='Seconds at 24 fps'
 animate(t,n.outputs[0].path_from_id('default_value'),[-5.,295.],[-5./24.,295./24.])
 return n
def ocean():
 m,t=mat('Pacific • wind, suspended matter and breaking waves','#344f53')
 inp=node(t,'ShaderNodeAttribute',-4473,1548,attribute_name=KEY)
 film,live,shore=split(t,inp.outputs['Vector'],-4119,1582)
 depth=node(t,'ShaderNodeAttribute',-4196,1283,attribute_name='Water colour').outputs['Fac']
 v,n=geom(t)
 d=node(t,'ShaderNodeCameraData',-4293,-1351).outputs['View Distance']
 amt=smooth(t,d,126.,4892.,.0,.943,-3390,-1361)
 far=smooth(t,d,96.,229.,.0,1.,-3483,-1835)
 water=vec(t,'MULTIPLY',v,(1.,1.,.491),-3044,142)
 sec=seconds(t,-4279,218)
 def flow(dx,dy,x,y):
  a=vec(t,'SCALE',(dx,dy,0.),sec,x-270,y-120)
  return vec(t,'SUBTRACT',water,a,x,y)
 # The surface film drifts slowly downwind. Motion of the crest and the
 # backwash is already contained in the densities carried by the mesh.
 wind=flow(.356,-.198,-2567,428)
 chop=flow(.717,.050,-2563,-437)
 gnaw=calc(t,'MULTIPLY',sec,.237,x=-3018,y=876)
 wide=noise(t,wind,.541,4.887,.661,-2184,1536,gnaw)
 swirl=noise(t,wind,1.642,3.867,.517,-2169,935,gnaw)
 delta=vec(t,'SUBTRACT',swirl.outputs['Color'],(.5,.5,.5),-1863,943)
 p=vec(t,'ADD',wind,vec(t,'SCALE',delta,.746,-1605,964),-1411,971)
 cells=node(t,'ShaderNodeTexVoronoi',-1104,987,feature='DISTANCE_TO_EDGE',voronoi_dimensions='3D')
 connect(t,cells,'Vector',p);connect(t,cells,'Scale',2.716)
 ridges=smooth(t,cells.outputs[0],.13,.006,0.,.126,-818,856)
 tiny=noise(t,p,6.914,5.31,.671,-1098,436,gnaw)
 wide0=calc(t,'MULTIPLY_ADD',wide,1.082,-.555,x=-1574,y=1547)
 braid=calc(t,'MULTIPLY_ADD',swirl,.928,-.529,x=-1510,y=1301)
 pores=calc(t,'MULTIPLY_ADD',tiny,.894,-.46,x=-809,y=517)
 rough=calc(t,'ADD',wide0,braid,x=-805,y=1571)
 dots=calc(t,'ADD',pores,ridges,x=-421,y=821)
 var=calc(t,'ADD',rough,dots,x=-232,y=1432)
 linv=smooth(t,live,.042,.904,1.268,.413,-932,1982)
 base=calc(t,'MULTIPLY_ADD',var,linv,film,x=74,y=1543)
 f0=calc(t,'MULTIPLY_ADD',live,.241,base,x=282,y=1518)
 f=smooth(t,f0,.361,.892,0.,1.,491,1501)
 # Avoid a separate white cap on empty offshore facies where fields vanish.
 active=smooth(t,film,.084,.364,0.,1.,-372,1785)
 patches=calc(t,'MULTIPLY',f,active,x=739,y=1628)
 veins=calc(t,'MULTIPLY',shore,active,x=515,y=1848)
 lace=calc(t,'MULTIPLY_ADD',ridges,4.621,.264,x=197,y=2059)
 rim=calc(t,'MULTIPLY',veins,lace,x=757,y=1887)
 opacity=calc(t,'MAXIMUM',rim,patches,x=1021,y=1710)
 # Residual bubbles are still visible through the next green wave.
 mix0=calc(t,'MULTIPLY_ADD',film,.798,wide0,x=-372,y=1238)
 grad=smooth(t,mix0,.205,.889,.0,.614,118,1235)
 alpha=calc(t,'ADD',grad,depth,x=481,y=1169)
 tint=rgb(t,'MIX',(.0051,.0196,.0249),(.0274,.081,.073),alpha,764,1229,True)
 border=smooth(t,f0,.221,.957,.025,.612,829,988)
 green=rgb(t,'MIX',tint,(.145,.255,.229),border,1075,1131)
 white0=smooth(t,tiny,.143,.888,.291,.762,931,679)
 white=rgb(t,'MIX',(.31,.42,.445),(.881,.946,.964),white0,1236,767)
 color=rgb(t,'MIX',green,white,opacity,1515,1215)
 base0=vec(t,'MULTIPLY',chop,(1.,.568,1.03),-2121,-544)
 mini=noise(t,base0,4.279,3.326,.593,-1663,-544,gnaw)
 veil=noise(t,chop,11.427,3.369,.531,-1283,-789)
 base1=blend(t,.137,.316,far,937,161)
 roughness=calc(t,'MULTIPLY_ADD',opacity,.514,base1,x=1301,y=175)
 m0=calc(t,'MULTIPLY_ADD',mini,.763,veil,x=-1019,y=-439)
 speck=calc(t,'MULTIPLY',tiny,opacity,x=-464,y=96)
 amount=calc(t,'MULTIPLY_ADD',speck,.819,m0,x=-106,y=-276)
 a1=bump(t,amount,.01673,.926,306,-261)
 # Screen-size waves further away. Fade out in air, without the smooth
 # mirrored band which would result from geometry alone.
 off=vec(t,'MULTIPLY',chop,(1.,.58,.34),-1236,-1448)
 offshore=noise(t,off,.372,3.461,.609,-621,-1401,gnaw)
 mixn=calc(t,'MULTIPLY_ADD',far,.826,.152,x=-444,y=-1585)
 normal=bump(t,offshore,.557,mixn,628,-243,a1)
 p0=bsdf(t,color,roughness,normal=normal,spec=.5,x=1931,y=925)
 connect(t,p0,'IOR',1.333)
 # In the last hand-span of water, admit light from the actual strand.
 clear=calc(t,'SUBTRACT',1.,opacity,x=1528,y=1679)
 through=calc(t,'MULTIPLY',shore,clear,x=1765,y=1626)
 frac=calc(t,'MULTIPLY',through,.819,x=1994,y=1664)
 connect(t,p0,'Transmission Weight',frac)
 # Hold shore colours under the refracting surface rather than darkening
 # them twice. A transparent path allows the submerged sand to be lit.
 base2=rgb(t,'MIX',color,(.713,.844,.782),through,1767,1315)
 connect(t,p0,'Base Color',base2)
 ray=node(t,'ShaderNodeLightPath',1682,-412).outputs['Is Shadow Ray']
 tr=calc(t,'MULTIPLY',through,ray,x=2096,y=-538)
 tr1=calc(t,'MULTIPLY',tr,.748,x=2295,y=-553)
 raypass=color_shader(t,'Transparent',(.844,.947,.971),2047,-321)
 shadow=mix(t,tr1,p0,raypass,2358,838)
 sea=luminous(t,(.786,.966,1.154),1936,-139)
 f=mix(t,amt,shadow,sea,2576,924)
 finish(t,f,x=2890,y=851)
 return m
def load(i):
 return np.load(A/('sea%+04d.npy'%i)).astype('f')
def surface():
 p=np.load(A/'grid.npz')
 x=p['x'];y=p['y'];w=len(x);h=len(y)
 xx,yy=np.meshgrid(x,y)
 a=load(1)
 pos=np.column_stack((xx.ravel(),yy.ravel(),a[:,:,0].ravel()))
 idx=np.arange(w*h,dtype='i').reshape((h,w))[:-1,:-1].ravel()
 q=idx[:,None]+np.array([0,1,1+w,w],'i')
 o=fastmesh('Pacific • from sea cave to horizon',pos,q,sms=True,mat=[ocean()],co=SEA)
 # Lighten the water over the sand and over the footings of the stone.
 bed=np.load(S0/'bed.npz')
 j=np.clip(np.searchsorted(bed['y'],yy),0,len(bed['y'])-1)
 i=np.clip(np.searchsorted(bed['x'],xx),0,len(bed['x'])-1)
 z=bed['z'][j,i]
 mask=ease(xx,-122.,-91.)*ease(yy,151.,101.)
 shallow=ease(z,-3.81,.192)*mask
 attr(o.data,'Water colour','FLOAT',shallow.ravel()*.591)
 v=np.ascontiguousarray(a[:,:,1:4]).reshape(-1,3)
 attr(o.data,KEY,'FLOAT_VECTOR',v)
 o['Water level']='1.03 m NAVD88'
 o['Mesh extent']='Nested grid. Central 18.975 cm, stretching to the horizon.'
 o['Solver']='Eight shallow water steps per exposure, dispersive gravity wave bands, white water advection.'
 return o,pos,v
def update(src,f):
 o,pos,v=src
 a=load(f)
 pos[:,2]=a[:,:,0].ravel()
 v[:,:]=a[:,:,1:4].reshape(-1,3)
 o.data.vertices.foreach_set('co',pos.ravel())
 o.data.attributes[KEY].data.foreach_set('vector',v.ravel())
 o.data.update()
