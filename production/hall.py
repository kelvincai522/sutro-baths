from finishes import *
D=1.23
P=4.89
EAVE=12.58
W=23.4
N=84
R=17.95
def arch(u):
 return EAVE+sqrt(R**2-u*u)-sqrt(R**2-(W/2)**2)
A='01   Glasshouse • iron and glazing'
L='02   Power • lamps and wires'
def structure():
 log('Raising the prefabricated bays')
 g=B('Pacific window • ventilators and sashes',A)
 marine='ocean' in sys.argv
 if marine:
  from pacific import seaglass,seaward
  seawards=[seaglass(i) for i in range(4)]
  salt=random.Random(1931)
  seaward()
 panels=B('West elevation • seawashed glass',A,marine)
 g.span((-.27,-.2,-3),(.16,84.1,1.36),M.plinth)
 g.box((.1,42,1.36),(.41,84,.17),M.oxide)
 for i in range(12):
  y=i*7
  for j in range(10):
   y1=y+j*.7
   g.box((-.04,y1,6.85),(.137,.052,11.1),M.sash if j%5 else M.oxide)
   for k in range(9):
    z=1.43+1.22*k
    mg=choose([M.window,M.window,M.window,M.glass[0],M.glass[2],M.glass[4]])
    if marine:mg=seawards[salt.choice([0,0,1,2,2,3])]
    panels.quad((-.10,y1,z),(-.10,y1+.7,z),(-.1,y1+.7,z+1.22),(-.1,y1,z+1.22),mg,uv=[(0,0),(1,0),(1,1),(0,1)])
 for k in range(10):
  g.box((.015,42,1.43+1.22*k),(.17,84,.074 if k%3 else .19),M.oxide if k%3==0 else M.sash)
 g.span((-.31,-14,-2.88),(-.09,.21,EAVE+.39),M.pane)
 g.span((70.2,-14,-2.88),(70.4,84,EAVE+.54),M.pane)
 g.span((-.31,83.994,-2.88),(70.4,84.71,EAVE+.11),M.pane)
 g.span((-1,-15,-3.4),(71,85,-2.86),M.plaster)
 g.finish();panels.finish()
 for j in range(4):
  b=B('Plate columns | row '+str(j+1),A);k=B('Riveted connections | row '+str(j+1),A)
  x=W*j
  for vi in range(-2,13):
   y=7*vi
   b.box((x,y,EAVE*.5),(.12,.43,EAVE+.4),M.iron)
   for side in [-1,1]:
    b.box((x,y+side*.207,EAVE*.5),(.415,.042,EAVE+.4),M.iron)
    for s in [-1,1]:
     b.box((x+.071*s,y+.171*side,EAVE*.5),(.04,.058,EAVE+.4),M.edge)
     for z in steps(.42,EAVE,48):
      k.barrel((x+s*.155,y+side*.225,z),(x+s*.155,y+side*.246,z),.023,M.bolts,6,.017)
   if j==1 and 0<vi<=3:
    b.span((x-.53,y-.53,-2.7),(x+.53,y+.53,.2),M.plinth)
    b.box((x,y,.27),(1.16,1.16,.15),M.plaster)
    for zr,r in [(.38,.9),(.45,.69),(.53,.6)]:
     b.box((x,y,zr),(r,r,.09),M.iron)
   else:
    b.box((x,y,1.62),(.49,.49,2.2),M.plaster if j!=0 else M.iron)
    b.box((x,y,2.71),(.52,.52,.066),M.oxide)
   for z in [3.2,8.65,11.88,12.4]:
    b.box((x,y,z),(.445,.47,.11),M.edge)
   for direction in [X,-X,Y,-Y]:
    q=V((x,y,0))+direction*2.5
    if -.1<=q.x<=W*3+.1 and -14.1<=q.y<=84.1:
     b.beam((x,y,EAVE-2.69),(q.x,q.y,EAVE-.14),.15,.195,M.iron)
     b.beam((x,y,EAVE-2.31),(q.x,q.y,EAVE+.24),.047,.043,M.edge)
   if vi<12:
    b.box((x,y+3.5,EAVE-.05),(.26,7,.5),M.iron)
    b.box((x,y+3.5,EAVE-.32),(.385,7,.05),M.edge)
  b.finish(.006,1);k.finish()
 for bay in range(3):
  x0=bay*W;xc=x0+.5*W
  beam=B('Arched plate girders • bay '+str(bay+1),A)
  rods=B('Tension network • bay '+str(bay+1),A)
  bars=B('Glazing bars • bay '+str(bay+1),A)
  panes=B('Horticultural crown glass • bay '+str(bay+1),A)
  for j in range(-2,13):
   y=j*7.
   for i in range(16):
    u=W*(i/16-.5);v=u+W/16
    for ofs,w,h,m in [(0,.085,.441,M.roof),(.216,.316,.047,M.oxide),(-.216,.29,.05,M.oxide)]:
     beam.beam((xc+u,y,arch(u)+ofs),(xc+v,y,arch(v)+ofs),w,h,m)
    if i%2==0:
     beam.box((xc+u,y,arch(u)),(.155,.15,.452),M.oxide)
    if j<12:
     bars.box((xc+u,y+3.5,arch(u)+.307),(.104,7,.174),M.roof)
     bars.box((xc+u,y+3.5,arch(u)+.397),(.141,7,.045),M.oxide)
     for p in range(12):
      Y1=y+7*p/12;Y2=y+7*(p+1)/12
      bars.beam((xc+u,Y1,arch(u)+.47),(xc+v,Y1,arch(v)+.47),.052,.121,M.sash)
      m=choose([M.glass[0],M.glass[0],M.glass[1],M.glass[3],M.glass[2],M.glass[4]])
      panes.quad((xc+u,Y1,arch(u)+.482),(xc+v,Y1,arch(v)+.482),(xc+v,Y2,arch(v)+.482),(xc+u,Y2,arch(u)+.482),m)
   z0=EAVE-.16
   if bay!=2:
    for s in [-1,1]:
     u=xc+s*W*.5
     rods.beam((u,y,z0),(xc,y,EAVE+2.26),.059,.083,M.oxide)
     rods.barrel((u,y,z0+.18),(xc-s*2.925,y,arch(2.925)-.28),.021,M.steel,6)
     for z in [0,.084]:
      rods.barrel((u,y+z,EAVE-.6),(xc,y+z,EAVE+2.22),.019,M.steel,6)
   for i in range(-3,4):
    u=i*W/8
    z=EAVE+2.22*(1-abs(i)/4)
    if bay!=2:
     rods.beam((xc+u,y,z-.06),(xc+u,y,arch(u)-.05),.105,.079,M.roof)
     rods.box((xc+u,y,z),(.19,.195,.14),M.edge)
   if j<12:
    for i in [-1,1]:
     u=xc+i*W/4
     rods.barrel((u,y,arch(W/4)-.22),(xc,y+7,arch(0)-.16),.024,M.steel,6)
     rods.barrel((u,y+7,arch(W/4)-.22),(xc,y,arch(0)-.16),.024,M.steel,6)
    for off in [-1,1]:
     bars.box((xc+off*.53,y+3.5,arch(0)+.57),(.43,7,.09),M.oxide)
     bars.beam((xc+off*.93,y+3.5,arch(0)+.83),(xc,y+3.5,arch(0)+1.1),7,.07,M.cream)
     for ii in range(9):
      bars.box((xc+off*.52,y+ii*7/9,arch(0)+.78),(.054,.064,.52),M.edge)
  beam.finish();rods.finish();bars.finish();panes.finish()
 b=B('North and south • shiplap & stiffeners',A)
 for y,dy in [(84,1),(-14,-1)]:
  for j in range(3):
   xc=W*(j+.5)
   for i in range(24):
    u=W*(i/24-.5);v=u+W/24
    b.quad((xc+u,y+dy*.25,-2),(xc+v,y+dy*.25,-2),(xc+v,y+dy*.25,arch(v)+.54),(xc+u,y+dy*.25,arch(u)+.54),choose([M.pane,M.pane,M.wall,M.pane]))
    if i%2==0:b.box((xc+u,y-dy*.02,arch(u)*.5),(.16,.3,arch(u)+.48),M.cream)
   for k in range(1,12):
    z=.14+k*1.46
    hw=min(W*.5,sqrt(max(0,R*R-(z-arch(0)+R)**2)))
    if hw>.01:b.box((xc,y,z),(2*hw,.24,.105),M.cream)
 b.finish();lighting_fixtures()
def lighting_fixtures():
 b=B('Carbon arcs • glazed bowls with green enamel shades',L)
 for x,z0,ys in [(20.85,7.86,range(7,84,7)),(35.1,10.9,range(7,84,14)),(6.5,10.5,range(7,84,14)),(45.,6.66,range(7,84,7))]:
  for y in ys:
   z=z0;u=(x%W)-W*.5
   b.col(x,y,z+.45,arch(u)-.18,.012,M.black,6)
   b.lathe((x,y,z),[(-.27,.045),(-.24,.134),(-.17,.19),(0,.214),(.074,.18)],M.light,24)
   b.lathe((x,y,z),[(.032,.357),(.053,.36),(.155,.314),(.239,.235),(.259,.128),(.32,.125),(.335,.073),(.52,.064)],M.lamp,24)
   b.ring((x,y,z+.036),.357,.011,M.gold,Z)
   b.col(x,y,z+.018,z+.03,.344,M.lampback,24)
   b.col(x,y,z+.285,z+.362,.123,M.gold)
   b.ring((x,y,z+.547),.063,.013,M.black,Y,14)
   b.ball((x,y,z-.27),.035,M.bright,8,4)
 b.finish()
