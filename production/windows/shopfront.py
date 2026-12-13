"""The glasshouse, its board and batten ends, roof monitors, and the tramway.

The facade faces west, the Pacific is at negative X. All three great vaults
are separated by 23.4 m, the span used for the interior camera movement.
"""
from outcrop import *
from types import SimpleNamespace
FACE='04   Bathhouse • western elevation'
ARCH='05   The three spans'
WING='06   Ends and side buildings'
TRAM='07   Along the shore'
HALL='08   Through the glass'
R=17.95
WEST=-6.18;SOUTH=-30.53;NORTH=60.47
SPAN=23.4
DECK=5.78;FLOOR=4.55;EAVE=17.13
D=SimpleNamespace()
rand0=random.Random(145680)
uniform=rand0.uniform
sample=rand0.choice
fitting=random.Random(2224986)
def arch(u):
 return EAVE+sqrt(R*R-u*u)-sqrt(R*R-(SPAN*.5)**2)
def tint(name,srgb,salt,rough,met=.082):
 m,t=mat(name,srgb)
 v,n=geom(t)
 w=vec(t,'MULTIPLY',v,(.433,1.,.33),-2875,614)
 spot=noise(t,w,1.554,4.41,.697,-2227,667)
 speck=noise(t,v,17.424,2.92,.71,-1858,414)
 threshold=calc(t,'MULTIPLY_ADD',spot,.592,.0,x=-1293,y=833)
 mask=calc(t,'MULTIPLY_ADD',speck,.408,threshold,x=-1006,y=821)
 mix0=ramp(t,mask,[(.198,salt),(.386,mixrgb(srgb,salt,.391)),(.487,srgb),(.64,scale(srgb,1.142)),(.8,salt)],-765,814,'EASE')
 height=bump(t,speck,.00288,.24,-413,4)
 reflect=blend(t,rough+.151,rough-.118,spot,-334,325)
 if name.startswith(('White lead','Distemper','Lead and zinc','Pipe and bracket','Fluted tile','Weathered iron')):
  # Run marks concentrate below the eaves and on the bottom of the
  # stiles. A lower strip just above the walk collects the spray.
  st0=vec(t,'MULTIPLY',v,(3.648,6.133,.229),-2637,1995)
  runs=noise(t,st0,1.23,3.667,.714,-2211,2091)
  seep=noise(t,v,.298,4.15,.718,-2240,1537)
  pos=split(t,v,-2825,3042)[2]
  d=calc(t,'SUBTRACT',pos,6.119,x=-2478,y=3069)
  head=calc(t,'FLOORED_MODULO',d,2.64,x=-2214,y=3032)
  stain=smooth(t,head,.046,.694,.643,.036,-1832,3215)
  bottom=smooth(t,pos,6.043,7.911,.82,.015,-1857,2848)
  hip=smooth(t,pos,15.182,17.322,.084,.429,-1551,3044)
  end=calc(t,'MAXIMUM',hip,bottom,x=-1276,y=3014)
  drip=calc(t,'MAXIMUM',stain,end,x=-997,y=2718)
  drip0=calc(t,'MULTIPLY_ADD',seep,.429,runs,x=-1713,y=2123)
  rust=smooth(t,drip0,.413,.945,.067,.924,-1247,2004)
  flow=calc(t,'MULTIPLY_ADD',rust,drip,.146,x=-718,y=2494)
  shade=calc(t,'MULTIPLY_ADD',seep,2.613,-.996,x=-636,y=1934)
  modulation=calc(t,'MULTIPLY_ADD',shade,.216,flow,x=-341,y=2467)
  mix0=rgb(t,'MULTIPLY',mix0,(.511,.433,.369),modulation,-188,1518)
  # Rust bleeds down from the fastenings. Its strength depends on
  # exposure to wave spray, and on the joint above each length of timber.
  source=vec(t,'MULTIPLY',v,(1.78,1.95,.549),-2180,3895)
  churn=tex(t,SOURCE/'rusty_painted_metal_Diffuse.jpg',source,True,False,-1919,3911)
  grey=node(t,'ShaderNodeRGBToBW',-1659,3917)
  connect(t,grey,0,churn)
  grain=smooth(t,grey,.024,.346,.99,.026,-1359,3892)
  foot=smooth(t,pos,5.76,9.336,.97,.023,-1647,4453)
  section=calc(t,'MULTIPLY_ADD',foot,.749,stain,x=-1285,y=4332)
  local=calc(t,'MULTIPLY_ADD',runs,.374,section,x=-987,y=4093)
  scale1=calc(t,'MULTIPLY',local,grain,x=-633,y=4042)
  rain=smooth(t,scale1,.263,.936,.006,.619,-417,3901)
  mix0=rgb(t,'MULTIPLY',mix0,(.376,.253,.166),rain,57,2198)
  height=bump(t,rain,.0081,.382,-92,-537,height)
  reflect=calc(t,'MULTIPLY_ADD',rain,.114,reflect,x=-62,y=653)
 p=bsdf(t,mix0,reflect,met,normal=height,coat=.04)
 finish(t,p)
 return m
def glass(index,roof=False):
 w=uniform(.86,1.121)
 label=('Roof' if roof else 'Salt')+' glass • %02d'%index
 m,t=mat(label,'#73888a')
 v,n=geom(t)
 co=node(t,'ShaderNodeTexCoord',-3058,-14)
 # Streaks of salt running down each span. Variation in the support and in
 # the drawn glass keeps reflections from joining perfectly across the sash.
 u=vec(t,'MULTIPLY',v,(.69,4.7,.264) if not roof else (.3,7.16,.295),-2775,36)
 long=noise(t,u,1.16,4.734,.686,-2427,264)
 wash=noise(t,v,.218,4.75,.72,-2402,648)
 muck=calc(t,'MULTIPLY',long,.661,x=-1991,y=552)
 cover=calc(t,'MULTIPLY_ADD',wash,.339,muck,x=-1676,y=722)
 # Deposition along the lower putty line and the two shadow corners.
 pane=split(t,co.outputs['UV'],-2947,2017)
 edge=calc(t,'SUBTRACT',pane[0],.5,x=-2626,y=1786)
 edge=calc(t,'ABSOLUTE',edge,x=-2407,y=1888)
 side=smooth(t,edge,.314,.499,0.,.194,-2143,1847)
 sill=smooth(t,pane[1],.046,.238,.294,0.,-2224,2152)
 grime=calc(t,'MAXIMUM',side,sill,x=-1864,y=2221)
 glaze=smooth(t,cover,.216,.697,.004,.157 if not roof else .30,-1697,1725)
 wash0=noise(t,v,.372,4.561,.712,-2134,1251)
 wind=smooth(t,wash0,.23,.712,.506,1.221,-1646,1304)
 scale0=calc(t,'MULTIPLY_ADD',grime,wind,glaze,x=-1433,y=2104)
 dust=calc(t,'MULTIPLY',scale0,w*1.074,x=-1181,y=1747)
 film=blend(t,.022,.217,wash0,-1129,105)
 # Adjacent lights were glazed at different times. Draw the
 # waves in the sheet through the rolled glass, across the UV seams.
 local0=vec(t,'MULTIPLY',v,(.543,.912,1.237),-3202,-781)
 local1=vec(t,'ADD',local0,(.589*index,.116*index,-.649*index),-2951,-691)
 scum=noise(t,local1,1.434+.124*index,2.714,.689,-2420,-170)
 if not roof:
  panel=split(t,v,-3111,3037)[2]
  low=smooth(t,panel,6.26,11.76,1.,.0,-2826,3023)
  # Spray mist settles on the low lights. Keep the upper lights cool
  # and bright, with a few clearer replacements and a clouded group.
  dirt=calc(t,'MULTIPLY_ADD',wash0,.843,long,x=-2202,y=2741)
  run=smooth(t,dirt,.772,1.161,.0,.612,-1784,2894)
  portion=calc(t,'MULTIPLY',low,run,x=-1467,y=2866)
  hue=[.819,1.072,.893,1.263,.597,.779,1.482,1.096,.719][index]
  a0=calc(t,'MULTIPLY_ADD',dust,hue,portion,x=-935,y=2447)
  dust=calc(t,'MINIMUM',.761,a0,x=-687,y=1791)
  film=calc(t,'MULTIPLY_ADD',dust,.189,film,x=-774,y=-597)
  film=calc(t,'MULTIPLY',film,.563+.044*index,x=-458,y=-527)
 ripple=noise(t,v,4.27,2.8,.612,-2157,-501)
 fine=bump(t,ripple,.00175,.43,-1505,-415)
 waviness=bump(t,scum,.0181,.493,-1251,-235,fine)
 fr=node(t,'ShaderNodeFresnel',-901,715)
 fr.inputs['IOR'].default_value=1.525
 connect(t,fr,'Normal',waviness)
 r=calc(t,'MULTIPLY',fr,1.723,x=-633,y=821)
 fr0=calc(t,'MINIMUM',r,.96,x=-296,y=924)
 filt=scale((.871,.944,.932) if not roof else (.832,.898,.904),min(1.014,w))
 c=color_shader(t,'Transparent',filt,-900,312)
 a=color_shader(t,'Diffuse',(.458*w,.479*w,.442*w),-883,63)
 dusted=mix(t,dust,c,a,-541,432)
 gloss=node(t,'ShaderNodeBsdfAnisotropic',-176,-24)
 connect(t,gloss,'Color',(.956,.984,1.))
 connect(t,gloss,'Roughness',film);connect(t,gloss,'Normal',waviness)
 s=mix(t,fr0,dusted,gloss,197,617)
 finish(t,s)
 return m
def palette():
 D.glass=[glass(i) for i in range(9)]
 D.crown=[glass(i,True) for i in range(5)]
 D.bone=tint('White lead • exposed face','#d0c7ad','#655e51',.498)
 D.soffit=tint('Distemper • protected','#e4ddc9','#80786a',.438)
 D.toe=tint('Settled salt • dark finish','#493c33','#686054',.629)
 D.zinc=tint('Lead and zinc • pan flashings','#817c72','#413c35',.377,.646)
 D.iron=tint('Weathered ironwork','#4c4b43','#8c6746',.553,.418)
 D.tar=tint('Tarred joints • salt and pitch','#282923','#766d55',.763)
 D.rust=tint('Pipe and bracket','#614d3b','#3a342e',.453,.394)
 D.oak=photo('Bare redwood','rough_wood','#a88868',s=2.9,rough=.655,power=.413,fac=.911,lum=3.1,wear=.27)
 D.wet=photo('Creosote • old brace','dark_wood','#766450',s=3.729,rough=.554,power=.474,fac=.785,lum=2.695,wear=.387)
 D.split=photo('Replaced in redwood','rough_wood','#a88964',s=1.863,rough=.777,power=.427,fac=.672,lum=2.874,wear=.319)
 D.steel=photo('Oxide and scale on the rail','rusty_painted_metal','#544739',s=1.74,rough=.478,power=.576,fac=.732,lum=2.166,metal=.432,wear=.178)
 D.sill=photo('Sea-worn decking','wood_planks_grey','#988673',s=3.56,rough=.587,power=.572,fac=.836,lum=3.27,wear=.29)
 D.slats=[photo('Pacific • shiplap '+str(i),'white_plaster_02',c,s=2.57,rough=.524,power=.214,fac=.674,lum=1.627,wear=.193) for i,c in enumerate(('#cec9ba','#d2cebd','#ddd6c3','#cfccbc','#dcd3c2'))]
 D.tile=tint('Fluted tile • salt grey','#aba497','#656157',.511,.272)
 D.tile2=tint('Fluted tile • newly patched','#c5b9a0','#6d6755',.508,.276)
 D.raw=photo('Concrete • formed','concrete_wall_007','#aba38c',s=4.68,rough=.674,power=.608,fac=.913,lum=2.38,wear=.389)
 D.low=photo('Concrete • high water','concrete_layers_02','#736958',s=3.84,rough=.55,power=.584,fac=.862,lum=2.091,wear=.328)
 D.red=tint('Fired brick • power house','#805440','#ab937a',.669,.015)
 D.shade=basic('Under the eaves','#39332b',.847)
 D.foam=basic('Glazed coping','#e0ddd0',.36)
def interior():
 # The principal girder work, lamps, tanks, galleries and even the
 # toboggans in the distance are the same ones that appear inside.
 with bpy.data.libraries.load(str(ROOT/'scene'/'SURF.blend'),link=False) as (main,sub):
  starts=('Arched plate girders','Plate columns','Tension network','Amphitheatre • fascia','Brass lined beds','Carbon arcs','Clapboard front','Eastern promenade','Southern promenade','Flying rings and trapeze','Handrails and access steps','Hydraulic cement','Raised walkways','Seven toboggans','Springboard ','Tanks • retaining walls','Walkway • diagonal','North tank')
  sub.objects=[k for k in main.objects if k.startswith(starts)]
 z0=FLOOR
 total=0
 for o in sub.objects:
  assert not o.parent
  coll(HALL).objects.link(o)
  o.location.x+=WEST+(.358 if o.name=='Plate columns | row 1' else .082 if o.name.startswith('Southern promenade') else .0)
  o.location.y=o.location.y*(89.83/98.)+(SOUTH+13.418)
  o.location.z+=z0
  o.scale.y*=89.83/98.
  total+=len(o.data.polygons)
  o.visible_shadow=True
 log('Visible through the sash • %s objects %s faces'%(len(sub.objects),total))
 b=B('Behind the glass • pool return',HALL)
 q=basic('Deep water under first span','#194e4c',.184)
 b.flat(WEST+.19,WEST+67.,SOUTH+.41,NORTH-.6,FLOOR-.045,q)
 # East wall closes the lower galleries, with warmer timber behind glass.
 b.span((WEST+69.,SOUTH-14.,FLOOR),(WEST+70.,NORTH,EAVE),D.oak)
 b.finish()
def elevations():
 b=B('West elevation • sash and ties',FACE,True)
 p=B('West elevation • lights',FACE,True)
 q=B('Pacific • grilled vents',FACE,True)
 r=B('Footing • formed concrete',FACE,True)
 g=B('Plate work • eaves',FACE)
 x=WEST
 for j in range(15):
  y=SOUTH+j*7.
  # Cast covers over the column ends project above the gutter.
  b.box((x-.272,y,11.347),(.264,.404,12.62),D.bone)
  b.box((x-.384,y,11.416),(.102,.281,12.83),D.soffit)
  for side in (-1,1):
   b.box((x-.392,y+.182*side,11.67),(.121,.063,12.639),D.soffit)
   g.box((x-.421,y+.173*side,17.54),(.229,.065,1.33),D.zinc)
  for z,sz in [(6.11,.25),(8.307,.086),(11.14,.127),(14.106,.093),(17.33,.182),(17.66,.16),(18.72,.15)]:
   g.box((x-.28,y,z),(.492,.507,sz),D.soffit)
   for s in (-1,1):
    g.barrel((x-.543,y+.165*s,z),(x-.572,y+.165*s,z),.031,D.iron,8)
  g.box((x-.133,y,18.218),(.529,.574,1.167),D.bone)
  g.box((x-.416,y,18.218),(.042,.385,.631),D.tile)
  g.box((x-.085,y,18.84),(.756,.764,.104),D.zinc)
  for dz,w in [(.06,.83),(.146,.784)]:g.box((x-.08,y,18.84+dz),(w,w,.091),D.soffit)
  g.beam((x-.431,y,16.707),(x-1.023,y,17.481),.062,.066,D.iron)
  g.beam((x-.197,y,17.484),(x-1.076,y,17.511),.064,.092,D.iron)
  g.beam((x+.11,y,18.674),(x+1.245,y,18.613),.068,.09,D.iron)
  r.box((x-.109,y,3.48),(1.199,1.095,4.929),D.raw)
  r.box((x-.15,y,5.484),(1.513,1.426,.207),D.low)
  if j==14:break
  c=y+3.5
  r.box((x+.235,c,2.059),(1.04,7.037,6.969),D.raw)
  for i in range(4):
   z=4.807+i*.241
   r.box((x-.299,c,z),(.085,7.,.218),D.low)
  r.box((x-.072,c,5.808),(1.124,7.,.294),D.raw)
  r.box((x-.195,c,5.956),(.883,7.,.096),D.zinc)
  r.box((x-.265,c,5.99),(.742,7.,.123),D.sill)
  for z in (6.137,8.777,11.417,14.057,16.697):
   b.box((x-.147,c,z),(.213,6.839,.142),D.bone)
   b.box((x-.245,c,z-.059),(.116,6.693,.059),D.soffit)
   b.box((x-.286,c,z-.092),(.171,6.741,.027),D.zinc)
  for z in (16.951,17.111,17.271,17.431):
   b.box((x-.187,c,z),(.372,6.708,.167),sample(D.slats))
  # Reproduce one group of boarded lights. An upper band still admits sun.
  blind=j in (8,9)
  for i in range(11):
   j0=y+.221+i*.5962
   j1=j0+.5962
   if not blind:
    b.box((x-.137,j0,11.418),(.139,.055 if i%3 else .082,10.592),D.bone)
   else:
    b.box((x-.122,j0,11.418),(.126,.077,10.592),D.tile)
   for k in range(12):
    z=6.137+k*.88
    glass0=sample(D.glass)
    if blind and k<9:
     p.box((x-.108,(j0+j1)/2,z+.438),(.041,.599,.886),sample(D.slats))
     if k<3:
      for n in range(7):b.box((x-.191,(j0+j1)/2,z+.062+.1257*n),(.041,.6,.126),D.toe if not n%3 else D.sill)
     continue
    # Small variations in wind load shift each reflected glint.
    a=uniform(-.0097,.0097);c0=uniform(-.0101,.0101)
    lift=uniform(.18,.344) if k in (8,11) and i%3==1 and rand0.random()<.071 else 0.
    if (j,k) in ((3,8),(5,11),(6,8),(10,8),(11,11)) and i in {3,4,5}:
     lift={3:.293,5:.167,6:.21,10:.244,11:.199}[j]
    if lift:
     top=(x-.133,(j0+j1)*.5,z+.88)
     low=(x-.133-lift,(j0+j1)*.5,z)
     g.box(low,(.051,.603,.048),D.soffit)
     # Latch and hinges cast distinct slivers on the sash in side light.
     g.box((low[0]-.018,low[1]-.09,z+.021),(.051,.117,.061),D.iron)
     for t in (j0+.096,j1-.096):
      g.box((top[0]-.056,t,z+.873),(.067,.111,.042),D.iron)
     for u in [j0,j1]:
      g.beam((low[0],u,z),(top[0],u,z+.88),.044,.037,D.soffit)
      g.barrel((low[0],u,z+.011),(top[0],u,z+.113),.009,D.rust,7)
    p.quad((x-.111+a-lift,j0,z),(x-.111-a-lift,j1,z),(x-.111-c0,j1,z+.88),(x-.111+c0,j0,z+.88),glass0,uv=[(0,0),(1,0),(1,1),(0,1)])
    if k%3:b.box((x-.144,(j0+j1)/2,z),(.103,.5964,.047),D.soffit)
  # Cantilever struts, the projecting sheet-metal gutter and downspouts.
  g.box((x-.551,c,17.492),(.917,7.028,.165),D.bone)
  g.box((x-.891,c,17.598),(.228,7.049,.134),D.zinc)
  g.box((x-1.011,c,17.679),(.058,7.053,.108),D.iron)
  for i in range(6):
   u=y+.581+i*1.166
   g.beam((x-.269,u,17.04),(x-.822,u,17.45),.033,.049,D.rust)
  if j%3==0:
   a=y+.414
   g.tube([(x-.98,a,17.59),(x-.955,a,17.32),(x-.593,a,16.952),(x-.488,a,16.627),(x-.488,a,5.759),(x-1.208,a,4.765)],.093,D.zinc,12)
   for z in np.arange(6.044,17.,1.816):
    g.col(x-.488,a,z,z+.108,.119,D.rust)
    g.box((x-.321,a,z+.061),(.402,.071,.068),D.iron)
  # The copper fillet and its flat heads at the foot of the lights.
  g.box((x-.322,c,6.112),(.093,6.6,.083),D.zinc)
  for k0 in range(12):
   c0=y+.232+.591*k0
   g.barrel((x-.351,c0,6.112),(x-.393,c0,6.112),.0185,D.rust,7)
   if not blind and not k0%3:
    z=8.787+2.64*fitting.randrange(3)
    g.box((x-.275,c0,z+.017),(.036,.09,.191),D.zinc)
    for dz in (-.051,.061):
     g.barrel((x-.293,c0,z+dz),(x-.319,c0,z+dz),.017,D.iron,7)
  for k in range(41):
   q.box((x-.223,y+.253+.162*k,16.895),(.039,.055,.193),D.soffit)
  q.box((x-.186,c,16.895),(.028,6.59,.195),D.tar)
 b.finish(.0031,1);p.finish();q.finish();r.finish(.0164,2);g.finish(.0056,1)
 for o in coll(FACE).objects:
  o.scale.y=91./98.;o.location.y=SOUTH*(1.-91./98.)
def closure(x,y,side,number,high=False):
 # End wall is solid wood and iron. Vertical boards sit behind six raised
 # frames and a curved two-part cornice, with a gallery on the south end.
 g=B(f'Bay {number} • '+('north' if side>0 else 'south')+' end',WING,True)
 q=B('Sawn cover boards',WING,True)
 cap=B('Moulded bargeboards',WING)
 d=side
 g.span((x,y-.162*d,3.69),(x+SPAN,y+.091*d,EAVE),D.iron)
 g.span((x+.04,y+.09*d,4.18),(x+SPAN-.04,y+.129*d,5.25),D.raw)
 boards=162
 for i in range(boards):
  a=x+SPAN*i/boards;b=x+SPAN*(i+1)/boards
  h1=arch(a-x-11.7)+.143;h2=arch(b-x-11.7)+.143
  m=sample(D.slats)
  py=y+d*uniform(.152,.167)
  q.quad((a,py,5.126),(b,py,5.126),(b,py,h2),(a,py,h1),m)
  q.box((a,py+.018*d,(h1+5.126)*.5),(.013,.022,h1-5.126),D.tile)
 for k in range(7):
  xx=x+k*3.9;z=arch(3.9*k-11.7)+.077
  g.box((xx,y+d*.224,(z+4.62)*.5),(.182,.159,z-4.62),D.bone)
  g.box((xx,y+d*.289,(z+5.169)*.5),(.059,.08,z-5.169),D.soffit)
  for zi in (5.63,7.334,9.75,12.166,14.571,16.027):
   cap.box((xx,y+d*.253,zi),(.267,.21,.265),D.bone)
 for z in (5.26,5.526,7.34,9.756,12.172,14.588,16.027):
  w=.176 if z>5.7 else .363
  g.box((x+11.7,y+.199*d,z),(SPAN,.154,w),D.bone)
  g.box((x+11.7,y+.297*d,z+.5*w),(SPAN,.102,.047),D.soffit)
 for k in range(58):
  a=SPAN*k/58;b=SPAN*(k+1)/58
  z0=arch(a-11.7);z1=arch(b-11.7)
  for of,dz,w,h,m in [(.258,-.04,.346,.213,D.bone),(.339,.229,.367,.337,D.soffit),(.38,.395,.384,.098,D.tile),(.393,.48,.483,.065,D.zinc)]:
   cap.beam((x+a,y+d*of,z0+dz),(x+b,y+d*of,z1+dz),w,h,m)
 if d<0 and number==1:
  # Return flashing seals the angle where the two rows of piers meet.
  g.box((x-.152,y-.184,11.303),(.41,.174,12.296),D.tile)
  for j in (-.29,-.116):g.box((x+j,y-.263,11.284),(.038,.071,12.471),D.soffit)
  cap.barrel((x-.039,y-.38,5.713),(x-.039,y-.38,17.529),.069,D.zinc,12)
  for h in (5.661,7.224,9.247,11.712,14.321,16.972):
   cap.barrel((x-.039,y-.38,h),(x-.039,y-.38,h+.11),.084,D.iron,12)
  # Supply gallery and short ventilators visible in the Cliff House image.
  for i in range(5):
   xx=x+8.23+i*.539
   g.box((xx,y-.218,19.308),(.575,.293,.823),D.bone)
   g.box((xx,y-.387,19.302),(.437,.061,.663),sample([D.tile,D.sill,D.shade,D.sill]))
   for z in (19.11,19.34,19.575):g.box((xx,y-.442,z),(.451,.087,.034),D.soffit)
  g.box((x+9.313,y-.481,19.812),(3.17,.37,.13),D.zinc)
  for i in range(6):
   a=x+6.999+i*2.832
   g.beam((a,y-.295,14.267),(a,y-2.718,14.267),.176,.191,D.iron)
   g.beam((a,y-.372,12.749),(a,y-2.129,14.172),.131,.16,D.oak)
   g.beam((a,y-.314,12.638),(a,y-2.571,14.172),.055,.092,D.zinc)
   g.box((a,y-2.546,15.718),(.132,.143,2.947),D.soffit)
  g.box((x+14.467,y-1.411,14.391),(15.602,2.444,.143),D.oak)
  g.box((x+14.467,y-1.581,17.112),(15.928,2.967,.149),D.zinc)
  g.box((x+14.467,y-2.536,15.064),(15.598,.083,1.304),D.bone)
  for i in range(23):
   a=x+7.077+i*.67
   g.box((a,y-2.537,16.311),(.662,.072,1.166),sample([D.sill,D.shade,D.shade,D.tile]))
   g.box((a-.334,y-2.573,16.311),(.042,.085,1.22),D.soffit)
  for zi in (14.423,15.594,16.973,17.207):g.box((x+14.526,y-2.593,zi),(15.735,.144,.124),D.soffit)
  for i in range(3):
   a=x+1.28+6*i
   g.col(a,y-.435,4.29,15.163,.079,D.rust)
   for z in np.arange(6.,14.,2.35):g.col(a,y-.435,z,z+.082,.112,D.iron)
   g.beam((a,y-.435,15.16),(a+3.92,y-.398,15.16),.14,.144,D.rust)
 g.finish(.0061,1);q.finish();cap.finish(.008,1)
def roofing(j):
 sx=WEST+SPAN*j+11.7
 count=13 if j<2 else 16
 a=SOUTH if j<2 else SOUTH-21.
 b=NORTH
 g=B('Roof ribs • span '+str(j+1),ARCH,True)
 p=B('Glazed roof • span '+str(j+1),ARCH,True)
 c=B('Monitor and ventilators • span '+str(j+1),ARCH,True)
 for ix in range(18):
  u=-11.7+ix*1.3;v=u+1.3
  za=arch(u)+.49;zb=arch(v)+.49
  g.box((sx+u,(a+b)*.5,za-.047),(.105,b-a,.192),D.bone)
  g.box((sx+u,(a+b)*.5,za+.049),(.143,b-a,.033),D.zinc)
  for row in range(count*10):
   lo=a+.7*row;hi=lo+.7
   if not (6<ix<11):
    m=sample(D.crown)
    if abs(u)>10.59 and uniform(0,1)<.086:m=D.tile
    p.quad((sx+u,lo,za),(sx+v,lo,zb),(sx+v,hi,zb),(sx+u,hi,za),m,uv=[(0,0),(1,0),(1,1),(0,1)])
   wide=(row%10==0)
   g.beam((sx+u,lo,za),(sx+v,lo,zb),.127 if wide else .049,.126 if wide else .061,D.bone if wide else D.zinc)
  g.beam((sx+u,b,za),(sx+v,b,zb),.19,.19,D.soffit)
 ventspan=2.618
 za=arch(ventspan)+.36
 for s in (-1,1):
  x=sx+s*ventspan
  c.box((x,(a+b)*.5,za+.306),(.128,b-a,.815),D.bone)
  c.box((x,(a+b)*.5,za+.716),(.35,b-a,.116),D.soffit)
  c.box((x,(a+b)*.5,za-.005),(.279,b-a,.077),D.zinc)
  for k in range(2*count):
   y=a+1.75+3.5*k
   c.box((x+.075*s,y,za+.339),(.115,1.183,.438),D.iron)
   for z in (za+.149,za+.251,za+.353,za+.455):
    c.box((x+.132*s,y,z),(.131,1.191,.065),D.soffit)
  for k in range(count*8):
   y=a+.875*k
   c.beam((sx,y+.4375,za+1.312),(sx+s*(ventspan+.208),y+.4375,za+.711),.876,.084,D.tile if uniform(0,1)<.81 else D.tile2)
   c.beam((sx,y,za+1.35),(sx+s*(ventspan+.202),y,za+.752),.036,.065,D.zinc)
  for y in (a,b):
   c.poly([(sx,y,za-.098),(x,y,za-.108),(x,y,za+.719),(sx,y,za+1.324)],D.soffit)
   c.beam((sx,y,za+1.34),(x+.29*s,y,za+.734),.208,.156,D.bone)
 c.box((sx,.5*(a+b),za+1.371),(.197,b-a+.295,.107),D.soffit)
 g.finish();p.finish();c.finish(.0073,1)
def house():
 palette();elevations()
 for i in range(3):
  x=WEST+SPAN*i
  closure(x,SOUTH if i<2 else SOUTH-21.,-1,i+1)
  closure(x,NORTH,1,i+1)
  roofing(i)
 if 'empty' not in sys.argv:interior()
 line()
 station()
 log('All three halls are enclosed')
def line():
 # Tram rails and paired supply pipes, running from the south end along
 # the footing to the two intake works. See T03 / T05 / T16 / T17 / T18.
 lo=np.load(GROUND/'coast.npz')
 ztable=lo['height']
 def bed(x,y):
  return min(6.,float(ztable[round((y+124)*5-.5),round((x+140)*5-.5)]))
 b=B('Track and sleepers • along the seaward footing',TRAM,True)
 q=B('The piles and scarfs • aged timber',TRAM,True)
 g=B('Feed pipe and couplings',TRAM,True)
 x=-11.695
 pts=[]
 for a in np.arange(0.,89.2,.33):
  pts.append(V((x+.173*sin(a*.047126),a-27.26,5.836+.069*cos(.071*a))))
 last=pts[-1]
 radius=29.
 for t in np.arange(.33,31.32,.33):
  d=t/radius
  pts.append(last+V((radius*(cos(d)-1.),radius*sin(d),-.35*d)))
 a=pts[-1]
 for t in np.arange(.33,17.,.33):
  pts.append(a+V((-.899*t,.435*t,.014*t)))
 dirs=[];n=len(pts)
 for i,p in enumerate(pts):
  u=pts[min(n-1,i+1)]-pts[max(0,i-1)]
  dirs.append(V((u.y,-u.x,0.)).normalized())
 def corner(i,s=0.,h=0.):return pts[i]+dirs[i]*s+Z*h
 for i in range(n-1):
  # The cross-tie and the cap of each bent run normal to the
  # tangent at that station, including the curve out to the reservoir.
  angle=-atan2(dirs[i].y,dirs[i].x)
  assert (rv(-angle)@X).dot(dirs[i])>.99999
  if i%2==0:
   width=uniform(1.821,2.083)
   p=corner(i,uniform(-.042,.042),-.166)
   use=sample((D.oak,D.sill))
   if i in (6,18,20,44,46,110,152,154,190,224,242,244,320):use=D.split
   elif fitting.random()<.347:use=D.wet
   # Preserve the variation in the ends of the hewn sleepers.
   theta=-angle+uniform(-.036,.036)
   b.box(p,(width,uniform(.184,.257),.164),use,theta,tex=(uniform(0,2.1),uniform(0,4.)))
   for offset in (-.446,.446):
    for side in (-.096,.098):
     pos=corner(i,offset+side,-.013)
     b.box(pos,(.075,.179,.039),D.steel,theta)
     g.barrel(pos,pos+Z*.051,.023,D.iron,6)
  if i%4==0:
   j=min(n-1,i+4)
   for sign in (-1,1):
    axis=sign*.446
    a0=corner(i,axis,-.002);a1=corner(j,axis,-.002)
    b.beam(a0,a1,.082,.146,D.rust)
    b.beam(a0+Z*.074,a1+Z*.074,.11,.032,D.zinc)
    b.beam(a0-Z*.112,a1-Z*.112,.186,.042,D.tar)
    use=([D.wet,D.oak,D.sill,D.wet,D.oak,D.oak][(i//12+int(sign))%6] if i<268 else D.wet)
    if i in (72,76,80,216,220):use=D.split
    b.beam(corner(i,sign*.652,-.412),corner(j,sign*.652,-.412),.268,.346,use,tex=(uniform(.2,1.3),uniform(.1,4.8)))
    if i%12==0:
     for dy in (-1,1):
      station=min(n-1,max(0,i+dy))
      pos=corner(station,sign*.797,-.421)
      # Fish plates over the scarf, interrupted where timber was renewed.
      if fitting.random()>.16:
       b.box(pos,(.039,.197,.281),D.steel,-angle)
       for h in (-.081,.084):
        g.barrel(pos+h*Z,pos+h*Z+.054*dirs[station]*sign,.032,D.iron,6)
    if i%24==0:
     b.beam(corner(i,axis,-.004),corner(min(i+1,n-1),axis,-.004),.135,.11,D.iron)
   for j0 in range(7):
    s=-.949+.29*j0
    use=D.sill if uniform(0,1)<.631 else D.oak
    worn=fitting.random()
    if j0 in (0,6) and worn<.32:use=D.wet
    if .822<worn<.873:use=D.split
    h=fitting.uniform(-.049,-.041)
    q.beam(corner(i,s,h),corner(j,s,h),fitting.uniform(.259,.282),.074,use,tex=(uniform(.1,2.4),uniform(.18,5.29)))
   if i%12==0:
    for sign in (-1,1):
     v=corner(i,sign*.652)
     end=v+V((uniform(-.22,.21),uniform(-.165,.172),-5.92))
     use=fitting.choices((D.oak,D.wet,D.sill),(.314,.529,.157))[0]
     r0=fitting.uniform(.192,.232)
     q.barrel(end,v-Z*.566,r0,use,12,r0*.938)
     yv=(v-Z*.566).lerp(end,.101)
     q.barrel(yv,yv-Z*.117,r0+.019,D.steel,15)
     out=dirs[i]*sign
     g.barrel(yv-.046*Z+out*(r0-.013),yv-.046*Z+out*(r0+.069),.043,D.rust,6)
     q.box(v-Z*.568,(.549,.534,.143),D.sill,-angle)
     if i+12<n:
      used=fitting.choices((D.wet,D.oak,D.sill),(.396,.346,.258))[0]
      if i in (60,156,168,312):used=D.split
      p1=v-Z*.659
      p2=corner(i+12,sign*.652,-2.353)
      q.beam(p1,p2,.165,.16,used)
      if i in (36,84,132,144,216,240,264,288,312,348):
       q.beam(corner(i,sign*.802,-2.387),corner(i+12,sign*.802,-.699),.154,.148,D.wet)
      if i in (60,156,168,216,312):
       # Bolted cheeks on the repaired knees.
       a=p1.lerp(p2,.072)+out*.135
       b0=p1.lerp(p2,.366)+out*.135
       q.beam(a,b0,.092,.208,D.oak)
       for u in (.18,.79):
        hub=a.lerp(b0,u)
        g.barrel(hub,hub+out*.093,.043,D.iron,7)
    q.beam(corner(i,-1.23,-.665),corner(i,1.532,-.665),.325,.182,D.sill)
    g.beam(corner(i,.662,-.118),corner(i,2.28,-.397),.117,.152,D.iron)
   if i<305:
    for axis,zt,r in [(1.461,-.138,.216),(1.962,-.178,.153)]:
     a0=corner(i,axis,zt);a1=corner(j,axis,zt)
     g.barrel(a0,a1,r,D.iron,12)
     if i%20==0:
      g.barrel(a0,a0.lerp(a1,.138),r+.044,D.rust,18)
 if i>0:
  for sign in (-1,1):
   v=corner(n-1,.446*sign)
   q.beam(v-.2*dirs[-1],v+Z*.734,.177,.152,D.oak)
  q.beam(corner(n-1,-.836,.635),corner(n-1,.836,.635),.114,.242,D.sill)
 # One spur, from the service opening to the track.
 for yy in (-25.3,24.6,56.6):
  for i in range(21):
   xc=WEST-.54-i*.196
   q.box((xc,yy,5.891),(.192,2.264,.102),sample([D.sill,D.sill,D.oak]),tex=(uniform(.2,2.),uniform(.19,4.)))
  for s in (-1,1):
   q.beam((WEST-.4,yy+s*.924,5.625),(x+.671,yy+s*.924,5.625),.238,.321,D.oak)
   q.beam((WEST-.452,yy+s*.924,4.26),(x+1.185,yy+s*.924,5.429),.207,.196,D.sill)
 # Narrow intake steam pipes and a handcart left at the far end.
 xcart=x+.152
 for yy in [37.426,38.816]:
  for sign in (-1,1):
   a=(xcart+.401*sign,yy,6.163)
   q.barrel(a,(xcart+.5*sign,yy,6.163),.242,D.iron,17)
   q.barrel((xcart+.386*sign,yy,6.163),a,.273,D.iron,17)
   q.barrel((xcart,yy,6.163),a,.074,D.rust,12)
 q.box((xcart,38.14,6.372),(1.311,2.338,.22),D.tar)
 for i in range(6):
  for s in (-1,1):
   q.box((xcart+s*.605,38.14,6.513+i*.154),(.076,2.286,.142),D.oak)
   q.box((xcart,38.14+s*1.096,6.513+i*.154),(1.159,.081,.143),D.sill)
 for dx in (-.645,.645):
  for dy in (-.931,.931):
   q.box((xcart+dx,38.14+dy,6.878),(.042,.105,1.173),D.rust)
 b.finish(.0048,1);g.finish();q.finish(.007,1)
def station():
 b=B('Basin road • wave works',TRAM,True)
 q=B('Catch basin and outfall',TRAM,True)
 # The curved retaining wall at the northern end of the building.
 loc=V((3.85,62.582,5.31))
 line=[]
 for a in np.linspace(0.,pi*.942,66):
  w=loc+V((-11.584*cos(a),14.214*sin(a),0.))
  line.append(w)
  if len(line)>1:
   u=line[-2]
   q.beam(u-Z*2.418,w-Z*2.418,.841,4.948,D.raw)
   q.beam(u+Z*.092,w+Z*.092,.98,.214,D.bone)
 q.flat(-7.43,14.41,NORTH,72.,4.669,basic('Reservoir water','#184446',.097))
 # Concrete-lined channel extending past the toe of the cliff.
 pts=[(-14.21,76.93),(-21.65,85.389),(-31.41,91.146),(-40.575,94.649),(-46.426,95.977),(-49.48,98.236),(-51.53,101.541),(-51.77,105.665)]
 import sluice
 sluice.masonry(b,q,D,pts)
 sluice.stairs(D)
 sluice.stand(D)
 b.finish(.006,1);q.finish(.016,1)
 engine()
def engine():
 b=B('Steam plant • flues and boiler house',WING,True)
 for j,(x,y,z,h) in enumerate([(32.919,67.92,6.96,28.31),(20.58,66.21,5.91,29.81)]):
  r=.75 if j else 1.16
  b.box((x,y,z+2.51),(4.17,4.366,7.1),D.raw)
  b.col(x,y,z+3.47,h,r,D.iron if j else D.red,42,r*.751)
  for i in range(16):
   a=i/16.
   t=z+3.7+(h-z-3.71)*a
   b.col(x,y,t,t+.061,(1.-.249*a)*r+.011,D.iron,36)
  for t,rad0 in [(h-.91,.816),(h-.68,.891),(h-.559,.925),(h-.404,.946),(h-.183,.972),(h-.036,1.01)]:
   b.col(x,y,t,t+.129,rad0*r,D.red if not j else D.tar,36)
  b.col(x,y,h+.111,h+.141,.778*r,D.tar,36)
 b.box((27.,69.,10.349),(17.,15.642,8.997),D.sill)
 b.box((27.,69.,14.948),(18.137,16.313,.52),D.zinc)
 for x in np.arange(19.18,35.89,2.631):
  b.box((x,61.064,11.261),(1.411,.243,3.679),D.soffit)
  b.box((x,60.89,11.25),(1.13,.179,3.475),D.shade)
  b.box((x,60.787,11.43),(1.17,.071,.052),D.bone)
 b.finish(.01,1)
