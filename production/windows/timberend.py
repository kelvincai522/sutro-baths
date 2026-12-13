"""The timber building south of the hall. Axis from the overhead view.
The camera sees the kick of its eave, the vents, and a piece of the yard.
"""
from shopfront import *
YARD='09   The southern yard'
r0=random.Random(92753853)
u=r0.uniform
pick=r0.choice
doors=[]
def wing():
 start=V((4.02,-38.67,0.))
 # X across the façade towards Cliff House. -Y faces seaward.
 along=V((-.466,-.884,0.)).normalized()
 inward=Z.cross(along)
 rot=Matrix((along,inward,Z)).transposed()
 def loc(x,y,z):return start+float(x)*along+float(y)*inward+float(z)*Z
 length=35.385; span=17.22
 b=B('Bay above the yard • overlapping siding',YARD,True)
 g=B('Western overhang • window hoods and shutters',YARD,True)
 q=B('The roof • eaves and seam caps',YARD,True)
 t=B('Open shutters • supports and stays',YARD)
 def box(h,x,y,z,a,c,d,m,r=None):
  h.box(loc(x,y,z),(a,c,d),m,rot if r is None else rot@r)
 box(b,length*.5,span*.5,14.987,length,span,21.36,D.oak)
 box(b,length*.5,.423,5.11,length+.1,1.07,7.06,D.raw)
 # Boards overlap the next course and cast a small irregular shadow.
 for k in range(105):
  h=7.83+.169*k
  spans=[0.,6.936,13.429,23.81,29.58,length] if k%2==0 else [0.,4.305,11.17,17.82,27.133,length]
  for x0,x1 in zip(spans,spans[1:]):
   box(b,(x0+x1)*.5,-.096+u(-.003,.003),h,x1-x0-u(.007,.026),.056,.188,pick(D.slats),rx(-.131))
  for j in range(3):
   box(b,-.112,2.87+j*5.74,h,.057,5.736,.188,pick(D.slats),ry(-.143))
 box(b,length*.5,-.122,8.051,length+.273,.156,.373,D.bone)
 for x in np.linspace(.0,length,10):
  box(q,x,-.166,15.836,.122,.173,14.877,D.bone)
  box(g,x,-.188,23.68,.164,.212,1.325,D.soffit)
  box(g,x,-.278,24.58,.221,.514,.181,D.bone)
  g.beam(loc(x,-.215,23.97),loc(x,-.757,25.18),.135,.164,D.bone)
  box(g,x,-.378,25.211,.248,.831,.146,D.tile2)
  box(g,x,-.221,8.291,.237,.316,1.451,D.raw)
 for j in range(6):
  x=2.25+5.875*j
  box(g,x,-.15,23.043,4.411,.179,1.51,D.shade)
  for i in range(8):
   w=x-1.8695+.534*i
   m=pick([D.sill,D.tar,D.shade,D.shade,D.oak])
   box(g,w,-.253,23.042,.526,.045,1.478,m)
   box(g,w-.266,-.289,23.042,.047,.087,1.514,D.soffit)
  for h in (22.309,22.97,23.827):box(g,x,-.294,h,4.538,.116,.093,D.soffit)
  box(g,x,-.376,22.221,4.706,.393,.108,D.bone)
  for n in range(12):
   box(g,x-1.979+n*.361,-.443,23.182,.354,.052,1.526,pick(D.slats),rx(.242))
  box(g,x,-.566,22.443,4.467,.093,.082,D.zinc)
 # A row of roofed loading openings. The first two stand open in the
 # two photographs taken from above the Cliff House.
 for j in range(6):
  x=2.401+5.83*j;h=17.558
  box(g,x,-.157,h,3.445,.152,2.619,D.shade)
  for v in (-1.721,1.721):
   box(g,x+v,-.208,h,.127,.164,2.792,D.bone)
   box(g,x+v,-.221,h-2.872,.145,.143,2.912,D.sill)
   g.beam(loc(x+v,-.287,h-3.944),loc(x+v,-1.305,h-1.31),.144,.164,D.oak)
   t.barrel(loc(x+v,-.314,h-1.263),loc(x+v,-1.635,h-1.061),.021,D.rust,7)
  box(g,x,-.777,h-1.315,3.741,1.286,.143,D.oak)
  angle=r0.choice([.81,.67,.139]) if j>1 else .932-.178*j
  doors.append((x,angle,h))
  for k in range(18):
   c=2.77
   height=h+1.41-.5*c*cos(angle)
   reach=.292+.5*c*sin(angle)
   box(g,x-1.624+k*.1913,-reach,height,.189,.091,c,pick(D.slats),rx(-angle))
  for k in (-1,0,1):
   box(g,x,-reach+.112+k*.972*sin(angle),height+k*.972*cos(angle),3.511,.102,.115,D.oak,rx(-angle))
  box(g,x,-.374,h+1.422,3.855,.531,.145,D.tile)
  for v in (-1.46,1.46):
   g.beam(loc(x+v,-.309,h-1.16),loc(x+v,-.26-c*sin(angle),h+1.422-c*cos(angle)),.039,.044,D.rust)
 for y in [0.,span]:
  s=1 if y==0 else -1
  for k,(w,z,h,c) in enumerate([(.57,25.317,.143,D.soffit),(.781,25.54,.284,D.bone),(.913,25.72,.134,D.zinc)]):
   box(q,length*.5,y-w*.41*s,z,length+.748,w,h,c)
  for i in range(50):
   x0=-.21+i*.721
   q.beam(loc(x0,y-.787*s,25.771),loc(x0,span*.5,28.461),.736,.138,D.zinc if i%7 else D.tile)
   q.beam(loc(x0-.357,y-.82*s,25.844),loc(x0-.357,span*.5,28.547),.053,.093,D.iron)
 for xx in [-.22,length+.22]:
  q.quad(loc(xx,0.,25.56),loc(xx,span,25.56),loc(xx,span*.5+.1,28.45),loc(xx,span*.5-.1,28.45),D.bone)
 box(q,length*.5,span*.5,28.56,length+.738,.482,.119,D.zinc)
 for x in (.236,14.13,27.31):
  t.barrel(loc(x,-.377,8.126),loc(x,-.377,25.63),.127,D.zinc,16)
  for z in np.arange(9.,25.,2.04):t.barrel(loc(x,-.377,z),loc(x,-.377,z+.111),.16,D.rust,16)
 for z in (21.652,20.188):
  box(g,1.04,-.331,z,2.476,.611,.137,D.iron)
  for x in (.31,1.851):g.beam(loc(x,-.183,z-.562),loc(x,-.591,z-.067),.081,.081,D.iron)
 b.finish();q.finish(.008,1);g.finish(.0081,2);t.finish()
def lumber():
 # Cart and pale sawn stock visible in the south yard. Vary end grain,
 # weathered edges, and course depths to keep construction at human scale.
 b=B('South yard • timber, ash and service stairs',YARD,True)
 t=B('Short lengths of split timber',YARD,True)
 g=B('Western head of the tramway',YARD)
 raw=[tint('Cut stock %02d'%i,c,'#79563c',.753,.04) for i,c in enumerate(('#c5a47a','#dab88c','#ecce99','#ad8e64','#dac7aa','#c3a98e'))]
 b.span((-10.818,-46.614,3.728),(4.517,-31.213,5.927),D.low)
 b.span((-10.862,-46.717,5.923),(4.519,-31.1,6.012),D.raw)
 for k in range(3):
  xx=-4.716+k*2.09;yy=-34.92-k*.316
  for x in (-.92,.92):b.box((xx+x,yy-.674,6.114),(.198,4.61,.198),D.oak)
  for j in range([17,25,19][k]):
   z=6.291+j*.1328
   cols=27-r0.randrange(5) if j<9 else max(6,28-j+r0.randrange(-3,5))
   for row in range(cols):
    p=(xx+u(-.163,.178),yy+1.499-.1686*row+u(-.045,.032),z+u(-.036,.02))
    t.box(p,(u(1.647,2.05),u(.123,.169),u(.107,.133)),pick(raw),rz(u(-.035,.035))@ry(u(-.032,.032)))
 for j in range(16):
  x=-6.18-j*.308
  b.box((x,-33.36,6.013+j*.124),(.322,1.712,.14),D.oak)
  if j%4==0:
   for y in (-34.192,-32.528):
    b.box((x,y,6.484+j*.124),(.12,.12,1.12),D.bone)
 for y in (-34.192,-32.528):
  b.beam((-6.119,y,7.11),(-10.917,y,9.008),.08,.081,D.bone)
  b.beam((-5.96,y,5.878),(-10.95,y,7.762),.181,.24,D.oak)
 # A heavy crib of sleepers supports the turn at the end of the line.
 for j in range(19):
  x=-11.7+.037*j;y=-27.41-.419*j;z=5.78+.137*j
  b.box((x,y,z),(1.93,.192,.153),D.sill,rx(-.316))
  if j%3==0:
   for d in (-.762,.762):b.box((x+d,y,z-1.625),(.195,.21,3.122),D.oak)
 for d in (-.45,.45):
  g.beam((-11.71+d,-27.31,5.948),(-11.022+d,-35.126,8.516),.087,.142,D.rust)
  g.beam((-11.69+d,-27.31,5.614),(-11.007+d,-35.126,8.196),.261,.318,D.oak)
 b.box((-11.06,-35.47,8.574),(2.151,.242,.534),D.sill)
 # A water main and a short set of pipe spools lying at the wall.
 for j in range(6):
  y=-42.966+.437*j
  b.barrel((-4.441,y,6.232),(-1.215,y,6.232),.211,D.tar,12)
  b.barrel((-4.493,y,6.232),(-4.438,y,6.232),.248,D.rust,16)
  b.barrel((-4.512,y,6.232),(-4.49,y,6.232),.178,D.shade,16)
 for x in (-4.,-3.1,1.52):
  p=V((x,-31.314,6.012))
  g.barrel(p,p+Z*6.729,.078,D.zinc)
  g.beam(p+Z*6.729,p+X*2.871+Z*6.729,.152,.139,D.iron)
 b.finish(.009,1);t.finish(.006,1);g.finish(.003,1)
def rz(theta):return rv(theta)
def build():
 wing();lumber();stores()

def stores():
 # A single-wheel yard barrow. Stout runners bear on two splayed legs.
 # Dimensions in metres. The spokes seat into a turned hub, with an iron tyre.
 b=B('Yard barrow • raised shafts and a single iron tyre',YARD,True)
 t=B('Tools • hand-spliced hemp',YARD)
 base=V((-5.89,-40.08,6.012));a=rv(-.739)
 def p(x,y,z):return base+a@V((x,y,z))
 for d in (-1.,1.):
  b.beam(p(-.934,d*.105,.266),p(1.387,d*.397,.793),.067,.07,D.oak)
  b.barrel(p(1.326,d*.386,.782),p(1.58,d*.417,.841),.032,D.oak,12,.024)
  b.beam(p(.419,d*.248,.571),p(.61,d*.336,.015),.061,.057,D.sill)
  b.barrel(p(.59,d*.314,.063),p(.606,d*.323,.0),.041,D.iron,7)
  b.beam(p(.15,d*.246,.488),p(.58,d*.311,.172),.021,.025,D.iron)
  for j in range(2):
   b.box(p(-.034,.309*d+.041*d*j,.627+.147*j),(1.143,.032,.165),D.iron if j==0 else D.oak,a@rx(-.233*d))
  for x in (-.413,.344):
   b.beam(p(x,.281*d,.513),p(x,.379*d,.841),.023,.034,D.rust)
   for h in (.614,.796):b.ball(p(x,d*(.319+.38*(h-.614)),h),.018,D.zinc,7,4)
 for x in (-.602,.524):b.box(p(x,0.,.706),(.027,.682,.314),D.oak,a)
 for j in range(5):b.box(p(-.037,.124*j-.248,.536),(1.121,.127,.058),D.sill,a)
 c=p(-.757,0.,.288)
 axle=a@Y
 t.barrel(c-axle*.217,c+axle*.217,.031,D.iron,13)
 t.barrel(c-axle*.092,c+axle*.092,.067,D.sill,14)
 for side in (-1,1):
  t.ring(c+axle*.071,.067,.012,D.rust,axle)
  t.ring(c+axle*.014,.259,.028,D.oak,axle)
 t.ring(c,.28,.008,D.iron,axle)
 for i in range(12):
  v=a@V((sin(TAU*i/12.),0.,cos(TAU*i/12.)))
  b.beam(c+v*.061,c+v*.242,.023,.029,D.sill)
 for j in range(43):
  t.ball(p(u(-.486,.412),u(-.245,.243),u(.684,.824)),(u(.046,.104),u(.032,.107),u(.051,.083)),pick([D.toe,D.tar,D.iron]),7,5)
 b.finish(.0054,1);t.finish()
 b=B('Yard stores • oak kegs and hoops',YARD,True)
 for x,y,r,h in [(.013,-39.23,.298,.856),(-.72,-39.08,.327,.872),(-.3,-39.917,.286,.774),(-6.961,-35.306,.304,.887),(-7.727,-35.378,.217,.619)]:
  c=V((x,y,6.012))
  b.lathe(c,[(0.,r*.813),(.16*h,.937*r),(.5*h,r),(.847*h,.931*r),(h,.806*r)],D.oak,20,s=False)
  for z,w in [(.037,.851),(.238,.978),(.738,.978),(.961,.852)]:b.ring(c+Z*h*z,r*w,.018,D.iron,Z,20,6)
  b.col(x,y,6.012+h,6.025+h,.778*r,pick([D.toe,D.sill,D.oak]),20)
  for i in range(18):
   v=X*cos(TAU*i/18.)+Y*sin(TAU*i/18.)
   b.tube([c+v*r*w+Z*h*z for z,w in [(0.,.811),(.237,.967),(.5,1.),(.737,.961),(.986,.81)]],.0049,D.toe,5)
 for k in range(2):
  v=V((-.539,-40.934-k*.679,6.036))
  ts=np.linspace(0.,TAU*(6.497+k),265)
  b.tube([v+X*(.292+.011*sin(s*.35))*cos(s)+Y*(.252+.009*sin(s*.28))*sin(s)+Z*(s*.0052+.0031*sin(s)) for s in ts],.0163,D.oak,7)
 b.finish()
 b=B('At the doors • patches and ironmongery',YARD,True)
 # Replace two shutters, slightly darkened with salt. The hardware follows
 # the moving edge at the chosen opening angle.
 for x,angle,h in doors:
  start=V((4.02,-38.67,0.))
  slope=V((-.466,-.884,0.)).normalized();inside=Z.cross(slope)
  top=start+slope*x-inside*.292+Z*(h+1.41)
  along=-inside*sin(angle)-Z*cos(angle)
  face=Z*sin(angle)-inside*cos(angle)
  for j in (-1,1):
   knot=top+slope*1.361*j+face*.06
   b.beam(knot,knot+along*.551,.055,.021,D.iron)
   b.beam(knot+along*2.423,knot+along*2.723,.046,.023,D.zinc)
   for k in [.066,.357,2.51,2.682]:b.ball(knot+along*k+face*.013,.021,D.tar,7,4)
   b.barrel(knot-slope*.178,knot+slope*.178,.048,D.rust,9)
   lower=knot+along*2.697
   b.ring(lower+face*.019,.067,.011,D.rust,slope,12,5)
   hook=top+slope*1.593*j-inside*.714-Z*2.703
   b.tube([lower.lerp(hook,d)-Z*(.223*4*d*(1.-d)) for d in np.linspace(0.,1.,13)],.011,D.sill,6)
   b.barrel(hook-slope*.08,hook+slope*.08,.031,D.iron,7)
   base=top+slope*1.617*j+inside*.156-Z*2.465
   b.beam(base,base+inside*(-.878),.087,.065,D.toe)
 b.finish()
