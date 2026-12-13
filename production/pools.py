from joinery import *
from spec import *
def walkway(b,edges,pitch=.141,along=False):
 x1,y1,x2,y2=edges
 if along:
  x1,y1,x2,y2=y1,x1,y2,x2
 npanels=round((y2-y1)/pitch)
 for n in range(npanels):
  y=y1+(y2-y1)*(n+.5)/npanels
  x=x1
  while x<x2-.001:
   l=rand(2.8,5.655)
   if x2-x<l+1.26:l=x2-x
   w=(y2-y1)/npanels-.003
   xx=x+.5*l
   z=D-.036+rand(-.0014,.0014)
   b.box((xx if not along else y,y if not along else xx,z),(l-.003 if not along else w,w if not along else l-.003,.073),choose(M.boards),tex=(rand(0,5),rand(0,10)))
   if 'decor' in sys.argv:
    if not hasattr(b,'nails'):b.nails=B('Countersunk deck nails',T)
    nz=z+.03651
    for at in (x+.051,x+l-.051):
     for sig in [-1.,1.]:
      by=y+.241*sig*w;px,py=(by,at) if along else (at,by)
      b.nails.col(px,py,nz,nz+.0007,.0061,M.joist,9,.0057)
      b.nails.col(px,py,nz+.00067,nz+.0013,.00454,M.bolts,8,.00401)
   x+=l
def pole(b,x,y,z1,z2):
 b.col(x,y,z1,z2,.026,M.paint,9)
 b.col(x,y,z1,z1+.106,.043,M.copper,9)
 b.col(x,y,z1,z1+.022,.067,M.iron,10)
 for z in [z2,z2-.373]:
  b.col(x,y,z-.038,z+.038,.037,M.bottle,9)
 b.ball((x,y,z2+.038),.042,M.gold,8,4)
def rails(b,u,v,h=.862,mt=None):
 p=V(u);q=V(v)
 for t in steps(0,1,max(1,round((p-q).length/2.483))):
  x,y,z=p.lerp(q,t);pole(b,x,y,z,z+h)
 for r,ofs in [(.021,h-.37),(.027,h)]:
  b.barrel(p+Z*ofs,q+Z*ofs,r,mt or M.paint,10)
def ladder(b,p,angle=0,w=.59,d=1):
 with b.at(p,angle):
  for s in [-1,1]:
   u=s*w/2
   pts=[(u,-.292,-d),(u,-.292,D+.322)]
   pts+=[(u,.008-.3*cos(q),D+.322+.31*sin(q)) for q in steps(.08,pi,18)]
   pts.append((u,.308,D))
   b.tube(pts,.035,M.silver,10)
   b.col(u,.308,D-.069,D+.098,.064,M.gold,12)
   for z in [-.1,.872]:b.barrel((u,-.29,z),(u,.1,z),.025,M.silver,8)
  for z in np.arange(-.74,D,.293):
   b.box((0,-.292,z),(w+.051,.121,.038),M.cedar)
   b.box((0,-.303,z-.037),(w+.077,.071,.044),M.bottle)
def under(b,a,c,use=1):
 p,q=V(a),V(c)
 v=(q-p).normalized();strut=Z.cross(v)
 count=max(1,round((q-p).length/1.844))
 b.beam(p+Z*1.061,q+Z*1.061,.163,.215,M.joist)
 b.beam(p+Z*.073,q+Z*.073,.251,.276,M.plinth)
 b.beam(p+Z*.2,q+Z*.2,.278,.024,M.picket)
 b.barrel(p-Z*.079,q-Z*.079,.073,M.bottle,8)
 for j in range(count+1):
  k=p.lerp(q,j/count)
  b.box(k+Z*.628,(.096,.098,1.048),M.joist)
  b.box(k+Z*.237,(.154,.153,.132),M.iron)
  if j==count:continue
  k2=p.lerp(q,(j+1)/count)
  if use and j%5!=2:
   for z in [.327,.534,.741,.948]:b.beam(k+Z*z,k2+Z*z,.049,.107,M.joist)
  else:
   b.barrel(k+Z*.176,k2+Z*1.075,.017,M.steel,7)
   b.barrel(k+Z*1.075,k2+Z*.176,.017,M.steel,7)
def deck():
 log('Decking and pool shell')
 a=B('Tanks • retaining walls, coping and depths',T,True)
 b=B('Raised walkways • individual wet redwood planks',T,True)
 r=B('Handrails and access steps',T,True)
 r1=B('Walkway • diagonal iron supports',T)
 a.span((-.03,-.06,-3),(.204,84.078,.526),M.plaster)
 a.span((-.06,83.434,-3),(23.662,84.08,.543),M.plaster)
 for xx in [22.24,24.427]:
  a.span((xx-.087,22.196,-2.86),(xx+.087,83.883,.091),M.plaster)
 for i,y in enumerate(DIVIDERS):
  a.span((24.52,y-.129,-2.86),(47.169,y+.129,.167),M.plinth)
  walkway(b,(24.69,y-.466,46.839,y+.466),.154,True)
  for dx in [-1,1]:
   under(r1,(24.667,y+dx*.361,0),(46.813,y+dx*.361,0),i%2)
   rot=0 if dx<0 else pi
   for x in [27.442,37.273,43.632]:
    sign(r,'d'+str([4,5,6,5,4,3][i]),(x,y+dx*.475,.709),.897,.201,rot)
  rails(r,(24.889,y-.188,D),(39.024 if i==0 else 34.516 if i==5 else 43.94,y-.188,D))
  if i==5:rails(r,(36.553,y-.188,D),(44.21,y-.188,D))
  if i==0:rails(r,(41.35,y-.188,D),(44.21,y-.188,D))
  if i!=0:ladder(r,(43.887 if i%2 else 41.22,y-.462,0))
  sign(r,'tank'+str(i+2),(25.822,y-.24,1.724),.668,.311)
  sign(r,'heat'+str([100,90,85,80,75,70][i]),(31.755,y-.239,1.699),1.035,.264)
  if i%2==0:sign(r,'diving',(37.514,y-.24,1.809),2.16,.239)
  if i>0 and i<5:
   life(r,(46.608,y+1.222,2.225),-pi/2)
 walkway(b,(22,22,24.69,81.075),.138,False)
 walkway(b,(24.69,22,46.815,DIVIDERS[0]-.465),.142,False)
 if hasattr(b,'nails'):b.nails.finish()
 a.span((22.109,22.098,-2.86),(47,22.273,.098),M.plinth)
 under(r1,(22.123,22.123,0),(22.123,81.095,0))
 under(r1,(22.116,22.115,0),(46.816,22.115,0))
 under(r1,(24.611,31.344,0),(24.611,81.102,0))
 for q in space(22.092,46.8,1.265):
  r1.box((q,26.63,1.054),(.139,9.324,.201),M.joist)
 for y in space(22.125,81.013,1.05):
  r1.box((23.347,y,1.046),(2.64,.119,.182),M.cedar)
 # decking drain strip and bands
 for x in [22.023,24.654]:
  r1.box((x,51.532,1.123),(.117,59.11,.206),M.walnut)
  r1.box((x,51.54,1.215),(.051,59.132,.037),M.copper)
 for y in [22.038,30.872]:
  r1.box((35.719,y,1.123),(22.174,.099,.169),M.joist)
 for y in [24.44,31.48,40.82,50.16,58.877,65.91,75.52]:
  sign(r,'d'+str(5 if y<33 else (7 if y<47 else 9)),(21.94,y,.666),.944,.22,-pi/2)
 for xs in [25.621,32.33,37.666,44.82]:
  sign(r,'d4',(xs,21.929,.563),.89,.213)
 for y in [25.64,32.351,38.822,46.722,53.56,60.36,72.43]:
  if abs(y-38.822)>.2:ladder(r,(21.939,y,0),-pi/2)
 for start,end in [(22.177,23.45),(25.053,27.289),(32.331,45.55)]:
  if start==32.331:start=34.546
  rails(r,(start,22.127,D),(end,22.127,D))
 sign(r,'diving',(40.054,22.062,1.836),2.432,.303)
 for c in [27.954,30.824]:
  t=(-1 if c<29.5 else 1)
  stair(r,(c+t*1.833,21.168,-.504),(c,21.168,D),1.656,9,False,True)
 walkway(b,(27.94,20.322,30.855,22.),.157)
 for x in [28.117,30.74]:
  r1.box((x,20.429,.419),(.094,.094,1.514),M.iron)
 for y,s in [(36.35,-1),(39.14,1)]:
  stair(r,(21.036,y+s*1.83,-.524),(21.036,y,D),1.911,9,False,True)
  r1.box((20.143,y,.429),(.099,.099,1.518),M.iron)
 walkway(b,(20.049,36.32,22.,39.198))
 for y in [28,42,56,70,77]:
  life(r,(23.406,y-.324,2.581))
 for y in [35,49,63]:
  life(r,(23.102,y,2.512),-pi/2)
  for j in range(7):r.ring((23.17,y,3.335+j*.027),.23+rand(-.015,.025),.0138,M.hemp,X,24,6)
 a.finish();b.finish(.005,2);r.finish();r1.finish()
def slide(b,g,index):
 base=SLIDES[index];x,y,h,a,L=base;w=.984 if index in (0,1) else .826
 with b.at((x,y,0),a),g.at((x,y,0),a):
  coords=[bed(h,L,u) for u in steps(0.,1.,62)]
  for k,p in enumerate(coords[:-1]):
   q=coords[k+1]
   for s in [-1,1]:
    z0=.153 if k<46 else .128
    b.beam((p[0],s*w*.528,p[1]+.012),(q[0],s*w*.528,q[1]+.012),.099,.272,M.walnut)
    b.beam((p[0],s*w*.6,p[1]+.012),(q[0],s*w*.6,q[1]+.012),.034,.097,M.bottle)
   b.beam((p[0],0,p[1]-.124),(q[0],0,q[1]-.124),w,.159,M.joist)
  # continuous bent sheet, rivets and beaded edging
  g.grid([[(p[0],s*w,p[1]+(.011 if abs(s)>.45 else 0)) for s in (-.498,-.478,0,.478,.498)] for p in coords],M.brass,True,flip=True)
  for s in [-1,1]:
   pts=[(p[0],s*w*.526,p[1]+.149) for p in coords]
   g.tube(pts,.031,M.bright,10)
   g.tube([(p[0],s*w*.485,p[1]+.036) for p in coords],.025,M.gold,8)
   for i in range(0,63,4):
    u,z=coords[i]
    g.barrel((u,s*w*.59,z),(u,s*w*.638,z),.029,M.bright,7,.023)
   # Cross-frame and landing gate
   z0=D if index>=2 else -.348
   g.box((-.102,s*(w*.602),.5*(z0+h+.58)),(.125,.133,h+.58-z0),M.iron)
   if index>=2:
    g.box((-.886,s*(w*.602),.5*(z0+h+.58)),(.125,.131,h+.58-z0),M.iron)
    g.beam((.031,s*w*.61,D+.1),(-.887,s*w*.61,h-.117),.073,.109,M.walnut)
    g.beam((-.887,s*w*.61,D+.12),(.053,s*w*.61,h-.113),.065,.078,M.walnut)
    g.beam((-.117,s*w*.61,h-1.57),(1.463,s*w*.61,bed(h,L,1.463/L)[1]-.117),.077,.109,M.iron)
   for z in [h-.052,h+.552]:
    g.box((-.533,s*w*.6,z),(1.043,.124,.113),M.cedar)
   g.barrel((-.72,s*w*.6,h+.261),(-.094,s*w*.6,h+.261),.028,M.silver,9)
   g.barrel((.003,s*w*.59,h+.566),(.603,s*w*.565,h-.074),.043,M.copper,9)
   g.ball((-.113,s*w*.602,h+.643),.078,M.gold,10,6)
  g.box((-.541,0,h-.088),(1.141,1.379*w,.171),M.walnut)
  g.box((-.554,0,h+.009),(.999,w,.024),M.brass)
  for z in [h-.354,h-1.321,h-2.6]:
   g.box((-.097,0,z),(.162,w*1.379,.127),M.cedar)
  for s in [-1,1]:
   g.beam((L*.568,s*w*.418,-.45),(L*.568,s*w*.418,bed(h,L,.568)[1]-.071),.092,.097,M.iron)
   g.beam((L*.568,s*w*.438,-.111),(L*.795,s*w*.438,bed(h,L,.795)[1]-.049),.091,.112,M.cedar)
  g.box((L*.568,0,bed(h,L,.568)[1]-.202),(.139,w*1.176,.122),M.copper)
  if index>=2:
   for s in [-1,1]:
    g.beam((-1.681,s*.333,D),(-1.039,s*.333,h+.14),.073,.089,M.cedar)
    g.barrel((-1.032,s*.334,h),(-1.032,s*.334,h+.591),.037,M.iron,9)
   for f in steps(.045,.956,13):
    k=-1.681+.642*f
    g.barrel((k,-.337,D+(h+.14-D)*f),(k,.337,D+(h+.14-D)*f),.033,M.silver,9)
  if index in [0,1]:
   for s in [-1,1]:g.beam((1.29,s*.39,-.426),(.488,s*.39,h-.261),.069,.091,M.cedar)
   for f in steps(.024,.941,17):g.barrel((1.29-.802*f,-.396,f*(h+.165)-.426),(1.29-.802*f,+.396,f*(h+.165)-.426),.034,M.silver,9)
  # Water supply pipe
  g.tube([(-.344,-w*.711,-.29),(-.344,-w*.711,h-.254),(-.333,-w*.695,h-.126),(-.216,-w*.649,h+.012),(.01,-w*.432,h+.082)],.057,M.copper,12)
def board(b,loc,index):
 x,y,h,a,l=loc
 with b.at((x,y,0),a):
  n=16
  for j in range(n):
   x0=(j+.5)*l/n
   b.box((x0,0,h-.051),(l/n,.602,.103),M.cedar)
   b.box((x0,0,h-.008),(l/n,.603,.025),M.ring)
   for s in [-1,1]:b.box((x0,s*.303,h-.063),(l/n,.013,.061),M.bottle)
  for i in range(3):
   b.box((l-.095-i*.11,0,h+.009),(.036,.601,.012),M.bottle)
  b.box((.273,0,h-.133),(.596,.746,.221),M.joist)
  for s in [-1,1]:
   b.barrel((.279,.342*s,h-.126),(1.268,.311*s,h-.149),.044,M.gold,9)
   b.beam((.281,.341*s,h-.83),(1.283,.31*s,h-.172),.066,.089,M.iron)
   for x1 in [.129,.391]:
    b.col(x1,s*.233,h-.036,h+.027,.023,M.silver,8)
  b.barrel((1.255,-.384,h-.141),(1.255,.384,h-.141),.07,M.black,10)
def apparatus():
 log('Forming brass toboggans and springboards')
 b=B('Seven toboggans • redwood bearers',S)
 g=B('Brass lined beds • flanges, uprights & ladders',S)
 for i in range(len(SLIDES)):slide(b,g,i)
 b.finish();g.finish()
 for i,p in enumerate(BOARDS):
  r=B('Springboard %d • ash and canvas'%(i+1),S)
  board(r,p,i)
  ob=r.finish()
  if i in BOUNCE:
   x,y,h,a,L=p
   attr=ob.shape_key_add(name='Resting',from_mix=False)
   flex=ob.shape_key_add(name='Spring',from_mix=False);flex.slider_min=-1.
   for pt in flex.data:
    u=max(0.,((pt.co.x-x)*cos(a)+(pt.co.y-y)*sin(a)-1.26)/(L-1.26))
    pt.co.z-=.113*u*u*(1.5-.5*u)
   t=np.arange(-.8,1.54,1/72)
   animate(ob.data.shape_keys,'key_blocks["Spring"].value',1+(BOUNCE[i]+t)*24.,recoil(t,i)*9.13)
 b=B('Flying rings and trapeze • main tank',S)
 for x,y0,y1,h in [(20.948,30.039,74.58,7.309)]:
  b.box((x,(y0+y1)*.5,h),(.161,y1-y0,.201),M.cream)
  b.box((x,(y0+y1)*.5,h-.099),(.221,y1-y0,.031),M.bottle)
  for y in steps(y0,y1,6):
   for i in [-1,1]:
    b.barrel((x,y+i*.153,h),(23.419,y+i*2.556,EAVE-.367),.02,M.steel,7)
   b.col(x,y,h-.204,12.816,.033,M.oxide,9)
   b.box((x,y,h),(.255,.112,.242),M.gold)
 for y in [33.221,49.691,62.43,65.54,71.943]:
  ring=B('Pair of flying rings • %.2fm'%y,S)
  for k in [-1,1]:
   top=V((0,k*.391,0.));bot=V((-.117,k*.304,2.722+(.062 if k>0 else 0)-7.193))
   # Brass stirrup bolted through the bearing beam, eye and whipped hemp below.
   sy=y+k*.391
   b.box((20.948,sy,7.31),(.243,.115,.244),M.copper)
   b.box((20.948,sy,7.193),(.248,.145,.029),M.bright)
   b.barrel((20.804,sy,7.307),(21.09,sy,7.307),.0347,M.gold,8)
   b.ring((20.95,sy,7.147),.054,.015,M.iron,Y,20)
   ring.ring(top-Z*.112,.041,.0142,M.bright,X,20)
   ring.barrel(top-Z*.13,bot,.019,M.hemp,8)
   ring.col(top.x,top.y,-.283,-.141,.032,M.hemp,10)
   for z0 in [-.155,-.203,-.26]:ring.ring(top+Z*z0,.032,.0073,M.copper,Z,12)
   ring.ring(bot-Z*.137,.148,.022,M.cedar,Y,18)
   ring.col(bot.x,bot.y,bot.z,bot.z+.13,.033,M.copper,8)
  ob=ring.finish()
  ob.location=(20.95,y,7.193)
  t=np.arange(0,60.1,2/24.)
  angle=pendulum(t) if y==RING_Y else .0063*np.sin(1.48*t+y)
  animate(ob,'rotation_euler',1+t*24,angle,index=1)
 b.finish()
def pools():
 if "damp" in sys.argv:
  from wetwood import weather
  weather()
 deck();apparatus()
 from linen import linens
 linens()
 if 'dry' not in sys.argv:
  from surface import seawater
  seawater()
 else:
  b=B('Water • layout');b.flat(0,47,0,84,0,basic('Sea','#236269',.18,.371));b.finish()
