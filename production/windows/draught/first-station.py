"""The catch basin channel, timber return stairs and indicator frame.
Positions are estimates derived from the visible profile in T16–18.
"""
from outcrop import *
from types import SimpleNamespace
R=random.Random(163351)
uniform=R.uniform
choice=R.choice
THERM='Tide stain • the intake channel'
QUAY='Draining stone at the sluice'
STAIR='Two flights • above the basin'
CAP='Indicator and gate shelter'
def facing(band=0):
 # Photographed surface relief at two scales, with an exposed upper
 # strip, mineral scouring around the wet line and algae below it.
 m,t=mat(THERM+'   •   '+str(band),'#80796b')
 v,n=geom(t)
 q=vec(t,'ADD',v,(.571*band,-1.24*band,.86*band),-3440,1104)
 low=noise(t,v,.282,4.73,.646,-3168,3370)
 bank=noise(t,v,.711,5.12,.683,-3168,2853)
 fine=noise(t,q,7.625,2.795,.673,-2879,2327)
 column=vec(t,'MULTIPLY',v,(2.53,2.503,.124),-3301,1642)
 streak=noise(t,column,1.406,4.668,.65,-2917,1665)
 z=split(t,v,-3409,4072)[2]
 level=calc(t,'MULTIPLY_ADD',bank,1.323,z,x=-2723,y=3873)
 seep=calc(t,'MULTIPLY_ADD',fine,.561,level,x=-2488,y=3591)
 zone=calc(t,'MULTIPLY_ADD',low,1.911,seep,x=-2171,y=3863)
 wet=smooth(t,zone,3.316,4.787,.937,.0,-1834,4352)
 kelp=smooth(t,zone,3.417,4.098,.694,.0,-1645,3852)
 flakes=smooth(t,zone,3.617,4.466,.0,.927,-1667,3236)
 thin=smooth(t,zone,4.512,5.196,.919,.0,-1441,2916)
 rim=calc(t,'MULTIPLY',flakes,thin,x=-1123,y=3168)
 run=calc(t,'MULTIPLY_ADD',streak,.816,bank,x=-2232,y=2518)
 stain=smooth(t,run,.826,1.387,.0,.82,-1898,2517)
 mix0=smooth(t,low,.293,.763,.0,1.,-1330,1451)
 d,h,r=maps(t,'concrete_layers_02',q,3.52,-2768,939,True,False)
 a,b,c=maps(t,'concrete_wall_007',q,4.167,-2805,-112,True,False)
 lum=rgb(t,'MIX',d,a,mix0,-1259,841)
 # Staining spills down from the straps, with an irregular boundary
 # where the damp mortar stays dark between sets.
 scale0=(.935,1.05,.793,.669,1.135)[band]
 base=rgb(t,'MULTIPLY',lum,(.98,.873,.716),.653,-1033,1226)
 tint=rgb(t,'MULTIPLY',base,scale0,1.,-764,1239)
 lift=rgb(t,'MIX',tint,(.261,.239,.191) if band!=0 else (.204,.181,.149),.177,-489,1174)
 wash=rgb(t,'MULTIPLY',lift,(.297,.231,.211),stain,-121,1244)
 splash=rgb(t,'MULTIPLY',wash,(.45,.479,.511),wet,129,1327)
 dark=rgb(t,'MIX',splash,(.016,.021,.014),kelp,429,1414)
 frost=calc(t,'MULTIPLY',rim,fine,x=-209,y=2492)
 color=rgb(t,'MIX',dark,(.46,.446,.385),frost,739,1491)
 rough=calc(t,'MULTIPLY_ADD',r,.218,.588,x=-833,y=243)
 gloss=calc(t,'MULTIPLY_ADD',wet,-.336,rough,x=-377,y=-18)
 m0=calc(t,'MULTIPLY_ADD',fine,.379,lum,x=-746,y=-408)
 nm=bump(t,m0,.057,.821,-369,-306)
 coat=calc(t,'MULTIPLY',wet,.573,x=433,y=-296)
 p=bsdf(t,color,gloss,normal=nm,coat=coat,x=1084,y=1379)
 connect(t,p,'Coat Roughness',.223)
 finish(t,p,x=1419,y=1386)
 return m
def corner(q,base,side,other,height=5.829):
 # Wedge faces bridge the change in bearing at each pour.
 a,b=[base-1.532*s for s in (side,other)]
 p=base-Z*5.524
 for i in range(9):
  u=a.lerp(b,i/9.);v=a.lerp(b,(i+1)/9.)
  q.quad(u-Z*5.344,v-Z*5.344,v,u,grey)
 q.beam(a+Z*.143,b+Z*.143,.384,.293,grey)
 q.beam(a+Z*.271,b+Z*.271,.412,.087,cap)
def masonry(b,q,D,pts):
 global grey,cap
 cap=D.low
 stone=[facing(i) for i in range(5)]
 grey=stone[0]
 r=B(QUAY,'07   Along the shore',True)
 prev=None
 for i,((x0,y0),(x1,y1)) in enumerate(zip(pts,pts[1:])):
  a=V((x0,y0,5.821));v=V((x1,y1,5.821));d=v-a
  n=V((d.y,-d.x,0.)).normalized();axis=d.normalized()
  if prev is not None:corner(q,a,prev,n)
  prev=n
  q.beam(a-2.603*Z,v-2.603*Z,3.026,5.233,grey)
  q.beam(a-.284*Z,v-.284*Z,3.081,.619,D.low)
  # Recessed joints of the outer wall opening over a wave-darkened
  # backing. Short courses of rough infill underneath the coping.
  z=.412
  while z<5.197:
   h=min(uniform(.334,.669),5.206-z)
   step=-.04
   while step<d.length-.05:
    span=min(uniform(.464,1.423),d.length-step+.01)
    if span<.025:break
    depth=uniform(.102,.189)
    tilt=uniform(-.025,.025)
    p=a+axis*(step+.005)-n*1.479+Z*(z+h*.5-5.821+uniform(-.029,.026))
    end=p+axis*max(.024,span-.013)+n*uniform(-.027,.018)+.5*tilt*Z
    r.beam(p,end,depth,h-.012,R.choices(stone,[.216,.22,.236,.176,.152])[0])
    step+=span
   z+=h
  for s in (-1.,1.):
   q.beam(a+1.33*s*n-Z*.075,v+1.33*s*n-Z*.075,.48,.58,D.low)
   q.beam(a+1.33*s*n+Z*.192,v+1.33*s*n+Z*.192,.54,.102,D.soffit)
  for j in range(int(d.length/.55)):
   t=j*.55/d.length
   b.beam(a.lerp(v,t)+1.45*n+Z*.283,a.lerp(v,t)-1.465*n+Z*.283,.165,.158,D.sill)
  for dx in (-.431,.431):
   b.beam(a+dx*n+Z*.451,v+dx*n+Z*.451,.083,.191,D.rust)
  for offs in [a+axis*.223,v-axis*.136]:
   p=offs-n*1.597
   r.beam(p+Z*.157,p-Z*.506,.061,.11,D.zinc)
   for hh in [.076,-.249,-.439]:
    r.barrel(p+hh*Z,p+hh*Z-.097*n,.035,D.iron,8)
 obj0=r.finish(.0171,2)
 obj0['Evidence']='Height and surface treatment interpreted from OpenSFHistory wnp71.0902 and wnp71.0895.'
def stairs(D):
 b=B(STAIR,'07   Along the shore',True)
 oak,sill,iron=D.oak,D.sill,D.iron
 timber=[D.oak,D.wet,D.sill,D.oak]
 def timber_post(point,ground,foot=.126):
  end=point-Z*.135
  h=end.z-ground
  base=V((point.x-.017,point.y+.035,ground))
  if h<.19:return
  b.beam(base,end,foot,foot,D.wet)
  d=end-.094*Z
  b.barrel(d-.121*Y,d+.121*Y,.03,iron,8)
  if h>.9:
   b.box(base+Z*.188,(foot+.165,foot+.167,.471),D.low)
 def rail(p,r,h=1.001):
  for z,h0 in [(h,.087),(.491,.056)]:
   b.beam(p+z*Z,r+z*Z,.072,h0,sill if z==h else oak)
  for t in np.linspace(0.,1.,round((r-p).length/1.743)+1):
   a=p.lerp(r,t)
   b.beam(a-.172*Z,a+(h+.023)*Z,.078,.081,choice(timber))
 def flight(start,end,num,width=1.39,posts=(),sides=(-1.,1.)):
  span=end-start
  flat=V((span.x,span.y,0.))
  t=flat.normalized()
  m=V((-t.y,t.x,0.))
  depth=flat.length/num;rise=span.z/num
  if rise>0:assert .05<rise<.228
  assert depth>.219
  for offset in [-.502,.472]:
   a=start+offset*m-Z*.174
   v=end+offset*m-Z*.174
   b.beam(a,v,.169,.246,oak)
  for j in range(num):
   pos=start.lerp(end,(j+.5)/num)+(.5*rise-.051)*Z
   b.beam(pos-.5*width*m,pos+.5*width*m,depth+.017 if rise else depth-.008,.086,choice(timber),tex=(uniform(0.,2.7),uniform(0.,3.3)))
  for s in sides:rail(start+.48*width*s*m,end+.48*width*s*m)
  for t0,h in posts:
   point=start.lerp(end,t0)
   b.beam(point-.81*m-.31*Z,point+.81*m-.31*Z,.234,.196,D.wet)
   for s in (-.53,.53):
    j=point+s*m-.159*Z
    timber_post(j,h,.179)
    if j.z-h>1.61:
     b.beam(j-1.179*Z,j-.179*Z+.673*t,.137,.149,sill)
     b.beam(j-1.178*Z,j-.179*Z-.673*t,.137,.143,oak)
 def deck(a,dims):
  x,y=dims
  for t in (-.414,.414):
   h=a+Y*(t*y)-.163*Z
   b.beam(h-.506*x*X,h+.506*x*X,.183,.222,oak)
  n=int(x/.23)
  for t in range(n):
   pos=a+X*(x*((t+.5)/n-.5))-.052*Z
   b.beam(pos-.5*y*Y,pos+.5*y*Y,x/n-.009,.094,choice(timber))
 # The lower walk goes behind the gate shelter. The first flight heads
 # to sea. From the intermediate landing the second returns inland.
 foot=V((-40.27,103.459,6.18))
 low=V((-40.38,97.038,6.18))
 flight(low,foot,24,1.46,((.364,1.88),(.91,1.83)))
 deck(foot+Y*.665,(1.844,1.497))
 rail(foot+.871*X,foot+.871*X+1.357*Y)
 rail(foot+.871*X+1.387*Y,foot-.89*X+1.387*Y)
 p=foot-.57*X+.681*Y
 a=V((-47.511,107.381,10.558))
 flight(p,a,22,1.372,((.35,2.01),(.78,1.223)))
 center=V((-47.769,108.416,10.558))
 deck(center,(2.017,3.526))
 for s in (-1.,1.):
  for j in (-1.,1.):timber_post(center+.787*s*X+1.418*j*Y-.126*Z,2.03,.221)
 rail(center-.986*X-1.717*Y,center-.986*X+1.717*Y)
 rail(center-.986*X-1.717*Y,center+.732*X-1.717*Y)
 rail(center-.986*X+1.717*Y,center+.715*X+1.717*Y)
 for s in (-1.,1.):
  pt=center+1.4*s*Y
  b.beam(pt-.86*X-2.48*Z,pt+.86*X-.343*Z,.142,.156,sill)
 second=V((-47.24,109.18,10.558))
 crest=V((-39.644,115.967,15.631))
 flight(second,crest,28,1.372,((.124,6.255),(.462,7.986),(.896,9.76)))
 deck(crest,(1.854,1.793))
 # A last short run seats on the survey ridge. End the handrails
 # beyond the top edge, where the crest path picks up the visitor.
 last=V((-39.511,121.056,16.57))
 flight(crest+.609*Y,last,14,1.318,((.138,11.45),(.784,13.71)))
 rail(crest+.896*X-.762*Y,crest+.896*X+.877*Y)
 ob=b.finish(.006,1)
 ob['Flights']='Two opposing flights with a timber landing. Upper posts reach the survey crest.'
 ob['Reconstruction']='Inferred from circa 1910–12 photographs of the intake, OpenSFHistory wnp71.0441 and wnp71.0902.'
def stand(D):
 b=B(CAP,'07   Along the shore',True)
 # Narrow open timber frame and measuring rod at the crest of
 # the gate, visible against the lower flight in the two photographs.
 cx,cy=-43.685,97.449
 for x in (cx-.891,cx+.891):
  for y in (cy-.963,cy+.963):
   b.col(x,y,5.689,9.59,.114,D.sill)
   for z in (6.671,8.02,9.311):b.col(x,y,z,z+.124,.139,D.iron)
  for z in [6.42,8.,9.35]:
   b.beam((x,cy-1.195,z),(x,cy+1.196,z),.139,.141,D.wet)
  b.beam((x,cy-.956,6.49),(x,cy+.952,8.089),.104,.145,D.wet)
 for y in (cy-.947,cy+.947):
  for z in (6.482,8.019,9.381):
   b.beam((cx-1.237,y,z),(cx+1.237,y,z),.149,.14,D.oak)
 b.box((cx,cy,9.617),(3.197,2.864,.149),D.soffit,ry(.151))
 for y in (cy-1.331,cy+1.331):
  b.box((cx,y,9.711),(3.253,.16,.239),D.wet,ry(.151))
  b.box((cx,y-.085,9.758),(3.283,.075,.108),D.zinc,ry(.151))
 b.box((cx,cy,6.258),(1.813,1.693,1.04),D.wet)
 b.col(cx,cy-.346,6.54,9.229,.072,D.iron,16)
 for x in (cx-.621,cx+.621):
  b.col(x,cy-.694,6.623,8.77,.066,D.zinc)
  b.barrel((x,cy-.815,8.443),(x,cy+.207,8.443),.233,D.iron,16)
 b.finish(.006,2)
def check(sc):
 for title in (STAIR,QUAY,CAP):
  ob=sc.objects[title]
  assert len(ob.data.vertices)>440
  assert all(m.use_nodes for m in ob.data.materials)
 for i in range(5):
  m=bpy.data.materials[THERM+'   •   '+str(i)]
  assert all(q.is_valid for q in m.node_tree.links)
 return True
