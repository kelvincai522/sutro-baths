from spec import seat_angle
from joinery import *
def dial(b,x,y,z):
 pos=(x,y,z)
 with b.at(pos):
  b.box((0,.08,0),(2.44,.36,2.61),M.walnut)
  for s in [-1,1]:
   b.box((s*1.146,-.141,0),(.118,.112,2.68),M.cedar)
   b.box((s*1.148,-.202,0),(.035,.022,2.42),M.bright)
   for t in [-1,1]:
    b.ball((s*.91,-.172,t*.907),(.098,.045,.098),M.bright,12,6)
   for j in range(3):
    b.box((0,-.062,s*(1.257+.063*j)),(2.49+.094*j,.39+j*.047,.083),[M.gold,M.walnut,M.gold][j])
  b.barrel((0,0,0),(0,-.234,0),1.099,M.iron,96)
  b.ring((0,-.24,0),1.076,.062,M.gold,Y,90,12)
  b.ring((0,-.262,0),1.025,.012,M.black,Y,90,8)
  b.ring((0,-.278,0),1.009,.012,M.bright,Y,90,8)
  b.poly([(1.023*u,-.268,1.023*v) for u,v in circle(96)],enamel('clock'),uv=[(.5+u*.5,.5+v*.5) for u,v in circle(96)])
  b.barrel((0,-.27,0),(0,-.406,0),.079,M.gold,25)
  b.ball((0,-.412,0),(.043,.016,.043),M.iron)
  if 'decor' in sys.argv:
   from club import bezel
   for j in range(96):
    u,v=2*pi*j/96,2*pi*(j+1)/96
    b.quad((1.043*cos(u),-.253,1.043*sin(u)),(1.043*cos(v),-.253,1.043*sin(v)),(1.043*cos(v),-.426,1.043*sin(v)),(1.043*cos(u),-.426,1.043*sin(u)),M.gold)
   bezel(b)
  for i in range(2):
   a=B(['Clock • hour hand','Clock • minute hand'][i],C)
   h=[.604,.897][i]
   a.box((0,0,h*.37),(.062-i*.019,.017,h*.965),M.black)
   k=.73*h
   a.poly([(0,-.009,h),(-.088+i*.022,-.009,k),(0,-.009,k-.117),(.088-i*.022,-.009,k)],M.black)
   a.ring((0,0,.447*h),.049,.017,M.black,Y,16)
   a.box((0,0,-.064),(.039,.016,.168),M.black)
   a.barrel((0,.008,-.144),(0,-.01,-.144),.057,M.black,18)
   o=a.finish();o.location=(x,y-.305-.049*i,z)
   animate(o,'rotation_euler',[1,1441],[rad([128.5,102][i]),rad([129.,108.][i])],1)
def sash(b,x,y,z,w=1.91,h=2.12,top=False):
 with b.at((x,y,z)):
  pane=M.win
  if 'decor' in sys.argv:
   from club import drape,window
   drape(b,x,w,h,top)
   pane=window()
  else:b.box((0,0,0),(w+.24,.15,h+.23),M.trim)
  for s in [-1,1]:
   for t in [-1,1]:
    if 'decor' in sys.argv:
     L1=s*w*.25;H1=t*h*.25;half=w*.25-.031
     b.pano(L1-half,L1+half,H1-h*.25+.005,H1+h*.25-.002,-.109,pane)
    else:b.box((s*w*.25,-.093,t*h*.25),(w*.5-.064,.045,h*.5-.047),M.win)
   b.box((w*.5*s,-.144,0),(.058,.081,h+.097),M.picket)
   b.box(((w*.5+.124)*s,-.134,0),(.062,.059,h+.177),M.trim)
   if top:
    b.beam(((w*.5+.23)*s,-.14,h*.5+.219),(0,-.14,h*.5+.726),.32,.12,M.trim)
    b.beam(((w*.5+.25)*s,-.14,h*.5+.296),(0,-.14,h*.5+.794),.372,.059,M.bottle)
    b.poly([((w*.5+.22)*s,-.02,h*.5+.18),(0,-.02,h*.5+.715),(0,-.02,h*.5+.18)],M.picket)
  b.box((0,-.137,0),(.074,.085,h+.098),M.trim)
  b.box((0,-.121,0),(w,.079,.058),M.trim)
  for z0,th,dep,mt in [(-.5*h,.148,.31,M.trim),(-.5*h-.13,.064,.2,M.picket),(.5*h+.11,.186,.237,M.trim),(.5*h+.241,.083,.353,M.picket)]:
   b.box((0,-.105,z0),(w+.41,dep,th),mt)
  if not top:
   b.barrel((0,.03,h*.5+.66),(0,-.11,h*.5+.66),.229,M.dark,24)
   b.ring((0,-.11,h*.5+.66),.251,.043,M.trim,Y,24)
   for i in range(-2,3):
    ww=sqrt(.214**2-(.075*i)**2)
    b.box((0,-.118,h*.5+.66+.075*i),(ww*2,.041,.031),M.sash)
def pavilion():
 log('Pavilion and clock')
 b=B('Clapboard front • box bays and return cornice',C,True)
 x=35.54;y=82.89
 b.span((23.36,81.06,-2.22),(48,84.02,D-.05),M.plaster)
 b.span((23.36,80.96,D-.19),(48,84,D),M.drywood)
 b.span((24.64,82.85,D),(49.25,84.04,P-.1),M.pale)
 for i in range(12):
  if i in [2,4,8,10]:
   door(b,25.75+1.85*i,82.78,D,c=M.door,ty=1)
  else:
   b.box((25.73+1.85*i,82.72,3.63),(1.17,.086,.45),M.win)
   b.box((25.73+1.85*i,82.631,3.358),(1.28,.147,.055),M.trim)
 b.span((23.15,79.56,P-.315),(48,84,P),M.drywood)
 for z,m,w in [(P-.3,M.bottle,.14),(P-.15,M.picket,.116),(P-.041,M.trim,.08)]:
  b.box((35.45,79.557,z),(24.7,.182,w),m)
 for x1 in steps(24.87,46.5,8):
  baluster_column(b,(x1,81.2,D),P-D-.31)
  b.beam((x1,81.19,P-1.1),(x1,79.8,P-.32),.091,.121,M.walnut)
 b.box((x,83.93,8.45),(21.9,.11,7.71),M.wall)
 for side in [-1,1]:
  b.box((x+6.46*side,83.27,8.414),(8.772,.62,7.21),M.pale)
  for j in range(43):
   z=P+.085+j*.168
   b.box((x+6.467*side,82.91,z),(8.716,.104,.162),M.pale if j%9 else M.wall)
   if z>9.04:b.box((x,82.911,z),(4.28,.106,.162),M.pale)
  for i in [.0,.13,.24]:
   q=x+side*(2.09+i);b.box((q,82.787,P+1.47),(.125,.204,2.95),M.trim if i!=.13 else M.picket)
  for j in [1.0,4.78,8.64]:
   q=x+side*(1.5+j)
   b.box((q,82.772,6.99),(.207,.308,4.16),M.trim)
   for z1 in [P+.18,8.87]:b.box((q,82.741,z1),(.343,.338,.25),M.picket)
  for off in [4.16,8.14]:
   sash(b,x+side*off,82.75,6.60,2.02,2.2)
   sash(b,x+side*off,82.74,10.78,1.776,1.65,True)
 for w,depth,c in [(2.105,82.64,M.trim),(2.236,82.623,M.picket),(2.285,82.676,M.trim)]:
  b.tube([(x+w*cos(a),depth,7.695+(1.195+(w-2.105))*sin(a)) for a in steps(0,pi,48)],.071,c,10)
 for n in range(40):
  a=pi*n/40;v=pi*(n+1)/40
  x1=x+2.13*cos(a);x2=x+2.13*cos(v);z1=7.686+1.21*sin(a);z2=7.686+1.21*sin(v)
  b.quad((x2,82.826,z2),(x1,82.826,z1),(x1,82.826,9.19),(x2,82.826,9.19),M.pale)
  b.quad((x2,82.826,z2),(x1,82.826,z1),(x1,83.89,z1),(x2,83.89,z2),M.cedar)
 b.box((x,83.88,6.966),(4.47,.07,4.174),M.door)
 for z,th,depth,m in [(P+.24,.14,.3,M.picket),(9.03,.159,.411,M.picket),(9.155,.136,.46,M.trim),(9.276,.104,.635,M.trim),(11.962,.234,.46,M.trim),(12.144,.116,.611,M.bottle)]:
  b.box((x,82.73,z),(22.389,depth,th),m)
 for x1 in steps(x-10.84,x+10.84,83):
  b.box((x1,82.647,8.877),(.108,.352,.173),M.trim)
  b.box((x1,82.572,11.798),(.112,.293,.184),M.picket)
 for j in range(3):
  p=(x-1.42,82.619,5.013+j*.241)
  b.box((x,p[1]+.288*j,p[2]),(4.22,.67,.241),M.walnut)
  b.box((x,p[1]-.333+.288*j,p[2]+.096),(4.22,.063,.034),M.gold)
 dial(b,x,83.28,7.144)
 for s in [-1,1]:
  lamp(b,x+s*2.47,82.575,7.08)
  lamp(b,x+s*9.89,82.628,7.08)
 for k,x1 in enumerate([24.35,26.61,30.46,32.63,38.526,40.8,44.422,45.71]):
  plant(x1,81.53,P,1.33 if k%2 else 1.73,choose([0,3,4,6]))
 fence(b,(23.48,79.632,P),(46.8,79.632,P),sp=.114)
 fence(b,(24.73,81.1,D),(46.732,81.1,D),h=.902)
 sign(b,'only',(36.07,80.984,1.726),6.08,.489,frame=M.trim)
 sign(b,'main',(x,79.493,5.252),5.412,.859,frame=M.gold)
 for x1 in [25.87,43.42]:
  life(b,(x1,79.416,5.262))
 sign(b,'nosmoke',(30.177,79.474,P+.631),1.362,.281)
 for x1 in [27.88,29.21,32.37,33.26,38.129,39.37,42.31]:
  chair(b,(x1,80.497,P),rad({27.88:24,29.21:-13,32.37:11,33.26:-33,38.129:11,39.37:-11,42.31:13}[x1]))
 b.finish()
def gallery_run(x,y,l,angle,side=0):
 b=B(('Eastern' if not side else 'Southern')+' promenade • doors and veranda',G,True)
 with b.at((x,y,0),angle):
  b.span((0,0,-2.84),(l,8.22,1.05),M.plaster)
  b.span((0,0,D-.21),(l,8.23,D),M.drywood)
  b.span((0,0,P-.268),(l,8.23,P),M.drywood)
  b.span((0,3.774,D),(l,9.84,7.813),M.pale)
  for h in [D,P]:
   for off,z,mt in [(.01,-.14,M.bottle),(-.08,-.049,M.walnut),(-.09,-.228,M.paint)]:
    b.box((l*.5,off,h+z),(l,.135,.082),mt)
   n=round(l/2)
   for i in range(n):
    q=(i+.5)*l/n
    if i%5==2:
     b.box((q,3.732,h+1.306),(1.89,.128,2.596),M.dark)
     b.box((q,3.611,h+2.522),(1.96,.177,.13),M.trim)
     sign(b,choose(['ladies','men','towels','exits','nosmoke']) if h==D else choose(['exits','nosmoke','cafe']),(q,3.6,h+2.29),1.37,.249)
     for s in [-1,1]:b.box((q+s*.92,3.66,h+1.284),(.12,.245,2.56),M.trim)
    else:
     door(b,q,3.728,h,w=1.34,h=2.269 if h==D else 2.204,c=choose([M.door,M.pane,M.pale]),ty=1 if h==P or i%4==1 else 0,num=i+10 if h==D else 0)
    if i%3==0:lamp(b,q+.805,3.545,h+2.055,.83)
   for j in range(2):
    b.box((l*.5,3.636,h+.14+j*.097),(l,.181,.096),M.bottle if not j else M.cedar)
  for i,q in enumerate(space(.046,l-.046,3.5)):
   if i%2==1:baluster_column(b,(q,.24,D),P-.26-D)
   b.beam((q,.1,P-.314),(q,3.78,P-.314),.126,.193,M.joist)
   b.beam((q,.33,P-1.14),(q,1.304,P-.369),.084,.116,M.cedar)
  if side:fence(b,(.09,.109,P),(l-.09,.109,P),1.031,2.32,.122)
  else:
   fence(b,(.09,.109,P),(66.946,.109,P),1.031,2.32,.122)
   fence(b,(68.392,.109,P),(l-.09,.109,P),1.031,2.32,.122)
  if side:
   fence(b,(.08,.081,D),(l-.08,.081,D),.81)
  else:
   for q in [1.4,12.3,22.89,31.55,41.06,50.37,59.82,69.12,76.72]:
    fence(b,(q,.061,D),(q+min(2.879,l-.01-q),.061,D),.85)
  for i,q in enumerate(space(1.6,l-1.6,4.25)):
   if i%3==1:life(b,(q,-.099,P+.435))
   if i%5==1:sign(b,'nosmoke',(q,-.025,P+.744),1.46,.281)
   if i%4 in [1,2,3]:
    rand(-.412,.412);rand(-.431,.4)
    chair(b,(q,.923,P),seat_angle(i,0,side));chair(b,(q+.79,.856,P),seat_angle(i,1,side))
  for i,q in enumerate(space(2.1,l-2.1,9.95)):
   if i%2==0:sign(b,'cafe' if i%4==2 else 'exits',(q,-.274,7.587),3.39,.51)
   p=V((x,y,P))+rv(angle)@V((q+.338,1.832,0))
   plant(*p,rand(.93,1.71),choose([0,1,4,6,7]))
  # Pierced rails on each tier, benching, central cross aisles and stairs.
  for ri in range(15):
   z=7.782+ri*.35+(ri>=6)*.05
   yy=.165+ri*.705+(ri>=6)*1.08
   b.span((0,yy,z-.469),(l,yy+.736,z),M.pale)
   b.box((l*.5,yy-.044,z),(l,.141,.08),M.cedar)
   b.box((l*.5,yy+.427,z+.28),(l,.449,.076),M.trim if ri%4 else M.picket)
   for uu in space(.239,l-.239,1.344):
    b.box((uu,yy+.412,z+.137),(.059,.283,.251),M.door)
   if ri in [0,6]:
    off=0 if ri==0 else 1.08
    if ri==6:b.box((l*.5,yy-.54,z-.518),(l,1.183,.23),M.walnut)
    fence(b,(.054,yy-off,z-.182),(l-.056,yy-off,z-.182),.828,2.61,.167,False)
  for u in list(space(2.11,l-2.11,12.5)):
   for ri in range(15):
    z=7.782+ri*.35+(ri>=6)*.05
    yy=.165+ri*.705+(ri>=6)*1.08
    b.box((u,yy+.358,z+.122),(1.364,.707,.454),M.door)
    b.box((u,yy+.01,z+.311),(1.369,.082,.084),M.picket)
   for s in [-1,1]:
    for dy,z,rise,run in [(.06,7.94,2.1,4.23),(5.459,10.1,3.15,6.34)]:
     b.beam((u+s*.666,dy,z+.55),(u+s*.666,dy+run,z+rise+.55),.062,.062,M.walnut)
     for f in [0,.5,1]:
      b.col(u+s*.666,dy+f*run,z+rise*f-.07,z+rise*f+.58,.023,M.bottle,7)
  b.span((0,11.921,4.6),(l,12.57,14.4),M.pane)
  b.span((0,12,0),(l,16.4,13.16),M.wall)
  b.box((l*.5,8.62,6.081),(l,6.551,2.84),M.wall)
  b.box((l*.5,2.66,7.508),(l,5.32,.243),M.cedar)
  b.box((l*.5,.064,7.55),(l,.268,.425),M.walnut)
  b.box((l*.5,-.075,7.299),(l,.108,.092),M.trim)
  b.box((l*.5,.06,7.794),(l,.324,.095),M.picket)
  for q in space(.16,l-.16,.471):
   b.box((q,-.071,7.371),(.192,.176,.142),M.picket)
 return b.finish()
def westend():
 b=B('North tank • catwalk and signage',C,True)
 b.span((.012,81.3,4.558),(23.58,84.021,4.89),M.drywood)
 b.box((11.71,81.26,4.597),(23.39,.231,.365),M.joist)
 for x in steps(.42,23.27,6):
  b.beam((x,83.926,1.611),(x,81.26,4.554),.142,.224,M.iron)
  b.box((x,83.712,2.326),(.149,.159,4.659),M.iron)
 fence(b,(.21,81.29,P),(10.881,81.29,P),.85,2.45,.165)
 fence(b,(12.52,81.29,P),(19.58,81.29,P),.85,2.45,.165)
 fence(b,(20.91,81.29,P),(23.17,81.29,P),.85,2.45,.165)
 sign(b,'caution',(9.446,83.592,8.354),5.092,2.546,frame=M.bottle)
 for k in [2.09,15.762,21.31]:life(b,(k,81.155,5.19))
 for x in [4.46,4.88,18.44,18.881]:
  b.col(x,81.232,-.72,5.37,.031,M.silver,9)
 for x in [4.67,18.66]:
  for z in np.arange(-.57,4.944,.284):
   b.barrel((x-.238,81.204,z),(x+.238,81.204,z),.023,M.paint,8)
 b.finish()
def rear_grotto():
 b=B('Rocks beneath southern promenade',F)
 b.span((0,.015,-2.8),(46.82,1.287,D+.08),M.rock)
 for j in range(95):
  x=rand(.11,22.86);q=rand(.38,2.59);r=rand(.36,1.22)
  b.ball((x,q,rand(-.4,1.17)),(r*1.23,r,1.39*r),M.rock,9,6,norm((rand(-1,1),rand(-.73,.73),1)))
 for x in space(.688,21.7,1.181):
  plant(x,rand(1.95,2.84),rand(.37,.792),rand(1.24,2.48))
 b.finish()
def galleries():
 pavilion();westend()
 gallery_run(46.843,81.51,78.3,-pi/2)
 gallery_run(46.799,3.221,46.69,pi,1)
 rear_grotto()
 b=B('Amphitheatre • fascia and stairs',G,True)
 sign(b,'south',(26.957,3.567,7.537),6.234,.712,pi,frame=M.gold)
 for k in [9.83,28.64,65.795]:
  stair(b,(48.49,k+5.88,D),(48.49,k,P),1.844,20)
  stair(b,(49.126,k+12.331,P),(49.126,k+7.668,7.83),1.742,16)
 b.finish()
 log('Galleries complete')
