"""Native geometry and materials of the western ocean at Point Lobos."""
from outcrop import *
import windglass
S0=HERE/'ground'/'reef'
A=S0/'sheet'
KEY='White water'
def seconds(t,x,y):
 n=node(t,'ShaderNodeValue',x,y)
 n.label='Seconds at 24 fps'
 animate(t,n.outputs[0].path_from_id('default_value'),[-5.,295.],[-5./24.,295./24.])
 return n
def ocean():
 m,t=mat('Over the pebbles • running water','#344f53')
 inp=node(t,'ShaderNodeAttribute',-4473,1548,attribute_name=KEY)
 film,live,shore=split(t,inp.outputs['Vector'],-4119,1582)
 depth=node(t,'ShaderNodeAttribute',-4196,1283,attribute_name='Water colour').outputs['Fac']
 v,n=geom(t)
 # Store the current waterline at the surface, and use the same
 # time field to recover the glistening stripe on the exposed fine sand.
 local=node(t,'ShaderNodeAttribute',-4542,3738,attribute_name='At the strand').outputs['Fac']
 def shore_mix(p,q,x,y):
  delta=calc(t,'SUBTRACT',q,p,x=x-196,y=y-195)
  return calc(t,'MULTIPLY_ADD',delta,local,p,x=x,y=y)
 bed=node(t,'ShaderNodeAttribute',-4102,3534,attribute_name='Shore datum').outputs['Fac']
 level=split(t,v,-4282,3111)[2]
 column=calc(t,'SUBTRACT',level,bed,x=-3774,y=3544)
 shallows=smooth(t,column,.052,1.111,1.,.04,-3552,3481)
 shore=shore_mix(shore,shallows,-3024,3414)
 # A few metres of white water over the offshore shelf. Beyond the
 # survey grid the gravity-wave field has progressively fewer samples.
 # Short occluded crests in this narrow patch carry the contact line.
 pos=vec(t,'SUBTRACT',v,(-98.645,328.8,1.1),-3628,4377)
 shoal=vec(t,'MULTIPLY',pos,(.0587,.051,.116),-3295,4163)
 offset=vec(t,'LENGTH',shoal,(0.,0.,0.),-3018,4342)
 d=node(t,'ShaderNodeCameraData',-4293,-1351).outputs['View Distance']
 amt=smooth(t,d,319.,7061.,.0,.807,-3390,-1361)
 far=smooth(t,d,96.,229.,.0,1.,-3483,-1835)
 water=vec(t,'MULTIPLY',v,(1.,1.,.491),-3044,142)
 sec=seconds(t,-4279,218)
 def flow(dx,dy,x,y):
  a=vec(t,'SCALE',(dx,dy,0.),sec,x-270,y-120)
  return vec(t,'SUBTRACT',water,a,x,y)
 # The surface film drifts slowly downwind. Motion of the crest and the
 # backwash is already contained in the densities carried by the mesh.
 flowmap=windglass.Wind(t,v,sec)
 wind=flowmap.slip(flow(.271,-.141,-2567,428))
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
 # Whiten the band around both outcrops as the crests go by.
 shelf=calc(t,'MULTIPLY_ADD',wide,.531,offset,x=-2562,y=4543)
 line0=smooth(t,shelf,1.006,1.645,1.,.0,-2273,4621)
 touch=smooth(t,shelf,.664,1.283,1.,.0,-2252,4303)
 rip0=calc(t,'MULTIPLY_ADD',swirl,.42,.084,x=-1690,y=4003)
 white0=calc(t,'MULTIPLY_ADD',line0,rip0,touch,x=-1401,y=4549)
 film=calc(t,'MAXIMUM',white0,film,x=-1002,y=4557)
 f0=calc(t,'ADD',f0,white0,x=-699,y=4516)
 # Residual aeration on the ebb meets dark seams in the breaking film.
 # The protected pocket of sand has less agitation than the open rocks.
 along=split(t,v,-4228,2556)[1]
 cove=smooth(t,along,-27.,-35.74,.0,1.,-3845,2527)
 key=calc(t,'MULTIPLY',cove,shore,x=-3433,y=2523)
 warp=vec(t,'MULTIPLY',p,(.693,1.372,.32),-1226,2492)
 centre=noise(t,warp,.864,5.112,.688,-926,2672,gnaw)
 fac=calc(t,'MULTIPLY_ADD',centre,1.418,swirl,x=-532,y=2512)
 break0=smooth(t,fac,.718,1.527,-.584,.034,-193,2552)
 f0=calc(t,'MULTIPLY_ADD',key,break0,f0,x=392,y=2421)
 f=smooth(t,f0,.334,.831,0.,1.,491,1501)
 # Avoid a separate white cap on empty offshore facies where fields vanish.
 active=smooth(t,film,.084,.364,0.,1.,-372,1785)
 patches=calc(t,'MULTIPLY',f,active,x=739,y=1628)
 veins=calc(t,'MULTIPLY',shore,active,x=515,y=1848)
 lace=calc(t,'MULTIPLY_ADD',ridges,4.372,.201,x=197,y=2059)
 rim=calc(t,'MULTIPLY',veins,lace,x=757,y=1887)
 opacity=calc(t,'MAXIMUM',rim,patches,x=1021,y=1710)
 # Measure the local water column. Within a few centimetres of the
 # strand it breaks into small fingers with a narrow line of froth and
 # a disc of clear water running up the beach in advance of the foam.
 sandrip=noise(t,v,2.16,4.813,.629,-2153,3063)
 rip=calc(t,'MULTIPLY_ADD',sandrip,.427,-.247,x=-1734,y=3333)
 wave=calc(t,'MULTIPLY_ADD',tiny,.229,-.084,x=-1476,y=3026)
 bias=calc(t,'ADD',wave,rip,x=-1182,y=3204)
 finger=calc(t,'MULTIPLY_ADD',bias,.796,column,x=-864,y=3554)
 line0=smooth(t,finger,.009,.108,1.,0.,-267,3691)
 skin=calc(t,'MULTIPLY_ADD',bias,.039,column,x=-867,y=4119)
 ends=smooth(t,skin,.0007,.0087,1.,.0,-482,4167)
 line=shore_mix(line0,ends,302,3872)
 filmedge=smooth(t,finger,.081,.279,.761,.0,26,3193)
 ebb=calc(t,'MULTIPLY',filmedge,key,x=242,y=3238)
 grit=smooth(t,fac,.61,1.348,.482,1.13,-284,2782)
 edge=calc(t,'MULTIPLY',ebb,grit,x=611,y=3024)
 loss=calc(t,'SUBTRACT',1.,edge,x=818,y=2913)
 opacity=flowmap.ribbons(opacity,shore,live,gnaw)
 opacity=calc(t,'MULTIPLY',opacity,loss,x=1173,y=2402)
 # Foam on the retreating sheet moves with the integrated local velocity.
 # The first few millimetres of water are clear and reflective.
 fleck=calc(t,'MULTIPLY_ADD',fac,.334,-.414,x=-451,y=5232)
 filo=calc(t,'MULTIPLY_ADD',tiny,.772,-.374,x=-432,y=5486)
 air=calc(t,'ADD',fleck,filo,x=-171,y=5552)
 streak=calc(t,'MULTIPLY_ADD',var,.789,air,x=38,y=5473)
 holes=calc(t,'MULTIPLY_ADD',streak,linv,film,x=257,y=5049)
 white0=calc(t,'MULTIPLY_ADD',live,.159,holes,x=501,y=5103)
 bubbles=smooth(t,white0,.203,1.164,.0,.929,743,5127)
 # Mottling in the leading wash. The surf that has rushed ahead
 # of the collapsing bore conveys fewer surviving bubbles.
 d0=calc(t,'MULTIPLY_ADD',bias,.418,column,x=316,y=4437)
 depth0=smooth(t,d0,.007,.235,.163,.987,792,4701)
 band=calc(t,'MULTIPLY',bubbles,depth0,x=1065,y=4843)
 base=calc(t,'MULTIPLY',band,active,x=1426,y=4681)
 opacity=shore_mix(opacity,base,1581,3997)
 # Residual bubbles are still visible through the next green wave.
 mix0=calc(t,'MULTIPLY_ADD',film,.798,wide0,x=-372,y=1238)
 grad=smooth(t,mix0,.205,.889,.0,.614,118,1235)
 alpha=calc(t,'ADD',grad,depth,x=481,y=1169)
 tint=rgb(t,'MIX',(.0042,.0171,.0199),(.0211,.069,.061),alpha,764,1229,True)
 border=smooth(t,f0,.294,.872,.007,.484,829,988)
 green=rgb(t,'MIX',tint,(.145,.255,.229),border,1075,1131)
 white0=smooth(t,tiny,.143,.888,.291,.762,931,679)
 white=rgb(t,'MIX',(.304,.411,.421),(.741,.856,.889),white0,1236,767)
 color=rgb(t,'MIX',green,white,opacity,1515,1215)
 base0=vec(t,'MULTIPLY',chop,(1.,.568,1.03),-2121,-544)
 mini=noise(t,base0,4.279,3.326,.593,-1663,-544,gnaw)
 veil=noise(t,chop,11.427,3.369,.531,-1283,-789)
 base1=blend(t,.123,.324,far,937,161)
 roughness=calc(t,'MULTIPLY_ADD',opacity,.514,base1,x=1301,y=175)
 m0=calc(t,'MULTIPLY_ADD',mini,.763,veil,x=-1019,y=-439)
 speck=calc(t,'MULTIPLY',tiny,opacity,x=-464,y=96)
 amount=calc(t,'MULTIPLY_ADD',speck,.819,m0,x=-106,y=-276)
 a1=bump(t,amount,.01326,.896,306,-261)
 # Screen-size waves further away. Fade out in air, without the smooth
 # mirrored band which would result from geometry alone.
 off=vec(t,'MULTIPLY',chop,(1.,.58,.34),-1236,-1448)
 offshore=noise(t,off,.372,3.461,.609,-621,-1401,gnaw)
 mixn=calc(t,'MULTIPLY_ADD',far,.826,.152,x=-444,y=-1585)
 # Oblique swell footprints in the distance. A coarser normal
 # integrates the chop which projects to a pixel or less.
 anc=bump(t,offshore,.636,mixn,628,-243,a1)
 widecap=noise(t,off,.0534,3.33,.625,-742,-1854,gnaw)
 medium=noise(t,off,.1589,1.095,.633,-743,-2384,gnaw)
 rl=calc(t,'MULTIPLY_ADD',widecap,4.41,medium,x=-156,y=-2182)
 wc=smooth(t,d,104.,269.,0.,.946,-89,-1668)
 normal=bump(t,rl,1.06,wc,864,-399,anc)
 normal=flowmap.waves(normal,d,opacity,cove,shore)
 p0=bsdf(t,color,roughness,normal=normal,spec=.5,x=1931,y=925)
 connect(t,p0,'IOR',1.333)
 slim=smooth(t,skin,.023,.223,1.,0.,2509,4157)
 film=calc(t,'MULTIPLY',slim,local,x=2736,y=3953)
 connect(t,p0,'Roughness',calc(t,'MULTIPLY_ADD',film,-.061,roughness,x=3002,y=4036))
 # The last clear tongue reflects the sky and lies flat against the strand.
 norm=rgb(t,'MIX',normal,n,calc(t,'MULTIPLY',film,.899,x=3089,y=3789),3345,3873)
 connect(t,p0,'Normal',norm)
 # In the last hand-span of water, admit light from the actual strand.
 clear=calc(t,'SUBTRACT',1.,opacity,x=1528,y=1679)
 through=calc(t,'MULTIPLY',shore,clear,x=1765,y=1626)
 frac=calc(t,'MULTIPLY',through,.874,x=1994,y=1664)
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
 vanish=calc(t,'MULTIPLY',line,key,x=1143,y=3682)
 transmission=smooth(t,column,.004,.145,.852,.051,2426,3206)
 thin=calc(t,'MULTIPLY',local,transmission,x=2813,y=3229)
 glimpse=calc(t,'MULTIPLY',thin,clear,x=3089,y=3422)
 vanish=calc(t,'MAXIMUM',vanish,glimpse,x=3362,y=3117)
 clear0=color_shader(t,'Transparent',(.984,.996,1.),2059,2691)
 shadow=mix(t,vanish,shadow,clear0,2503,1851)
 sea=luminous(t,(.578,.718,.904),1936,-139)
 # Long streaks of white wind foam just outside the break. Keep
 # the more distant band dark under the low cloud.
 hi=noise(t,off,.182,3.342,.631,1644,-1518,gnaw)
 n1=calc(t,'MULTIPLY_ADD',hi,.739,widecap,x=2082,y=-1281)
 wc1=smooth(t,n1,.988,1.154,0.,.819,2372,-1241)
 wp=calc(t,'MULTIPLY',wc1,wc,x=2627,y=-1172)
 surf=luminous(t,(1.463,1.731,2.119),2345,-838)
 spray=mix(t,wp,shadow,surf,2719,578)
 f=mix(t,amt,spray,sea,2936,924)
 finish(t,f,x=3189,y=851)
 return m
