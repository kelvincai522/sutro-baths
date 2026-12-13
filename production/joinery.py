from hall import *
G='03   Promenades • galleries and bleachers'
C='04   North pavilion • club rooms and clock'
F='05   Winter garden • potted palms'
T='06   Saltwater tanks • concrete and catwalks'
S='07   Aquatic apparatus • slides and swings'
I='08   Lettering • enamel signs'
@lru_cache(None)
def enamel(key):
 return image_mat('Typesetter • '+key,ART/(key+'.jpg'),.36,.12 if key!='clock' else .26,.04,True)
def sign(b,key,p,w,h,a=0,frame=None,thick=.064):
 with b.at(p,a):
  b.box((0,thick*.5,0),(w+.04,thick,h+.04),M.door if frame is None else frame)
  b.pano(-w/2,w/2,-h/2,h/2,-.003,enamel(key),UV)
  for x in [-.477*w,.477*w]:
   for z in [-.432*h,.432*h]:
    b.barrel((x,.002,z),(x,-.012,z),min(.015,h*.029),M.bright,8)
def post(b,x,y,z,h=.96,main=False):
 s=.14 if main else .102
 b.box((x,y,z+h*.5),(s,s,h),M.door)
 b.box((x,y,z+.118),(s+.025,s+.025,.218),M.bottle)
 for zz,d,dz,mt in [(z+.25,.026,.032,M.cedar),(z+h-.102,.025,.043,M.cedar),(z+h+.012,.06,.057,M.walnut),(z+h+.058,.031,.042,M.gold)]:
  b.box((x,y,zz),(s+d,s+d,dz),mt)
 if main:b.ball((x,y,z+h+.144),.076,M.walnut,10,6)
def fence(b,p,q,h=.985,pitch=2.33,sp=.137,fin=True):
 p=V(p);q=V(q);l=(q-p).length;n=max(1,round(l/pitch))
 b.beam(p+Z*.127,q+Z*.127,.093,.133,M.bottle)
 b.beam(p+Z*(h-.06),q+Z*(h-.06),.121,.092,M.door)
 b.beam(p+Z*h,q+Z*h,.16,.057,M.walnut)
 b.beam(p+Z*(h-.126),q+Z*(h-.126),.083,.025,M.picket)
 for i in range(n+1):
  k=p.lerp(q,i/n)
  post(b,*k,h,(i==0 or i==n or i%4==0) and fin)
  if i==n:continue
  k2=p.lerp(q,(i+1)/n)
  nsp=round((k2-k).length/sp)
  for j in range(1,nsp):
   r=k.lerp(k2,j/nsp)
   b.box(r+Z*(.49*h+.026),(.048,.048,h-.232),M.picket if i%6 else M.cedar)
def stair(b,foot,head,w,n,side=True,wet=False):
 a=V(foot);c=V(head);v=c-a;d=v.copy();d.z=0;h=v.z
 across=Z.cross(d).normalized()
 for i in range(n):
  k=a+(d*(i+.5)+Z*h*(i+1))/n
  b.beam(k-d/(2*n)-Z*.036,k+d/(2*n)-Z*.036,w,.072,M.joist if wet else M.cedar)
  t=k+d/(2*n)
  b.beam(t-across*(w*.5),t+across*(w*.5),.055,.066,M.gold if wet else M.trim)
  if not wet:
   t=k-d/(2*n)-Z*(h*.5/n)
   b.beam(t-across*(w*.5),t+across*(w*.5),.065,h/n,M.pale)
 for s in [-1,1]:
  off=across*(w*.5-.05)*s
  b.beam(a+off-Z*.1,c+off-Z*.1,.083,.24,M.bottle if wet else M.door)
  if side:
   if not wet:fence(b,a+off,c+off,.883,3.3,.13)
   else:
    b.barrel(a+off+Z*.78,c+off+Z*.78,.033,M.paint,10)
    for k in (a,c):b.barrel(k+off-Z*.11,k+off+Z*.79,.027,M.paint,8)
def life(b,p,rot=0):
 with b.at(p,rot):
  b.ring((0,0,0),.304,.076,M.ring,Y,40,12)
  for q in [pi/4+i*pi/2 for i in range(4)]:
   pts=[(.304*cos(a),0,.304*sin(a)) for a in steps(q-.224,q+.224,6)]
   b.tube(pts,.078,M.red,12)
   for k in [-1,1]:
    t=q+k*.195
    b.ring((.304*cos(t),0,.304*sin(t)),.079,.0038,M.hemp,(-sin(t),0,cos(t)),14,4)
  b.tube([((.419-.038*cos(4*a-pi))*cos(a),.008,(.419-.038*cos(4*a-pi))*sin(a)) for a in steps(0,TAU*63/64,63)],.011,M.hemp,6,True)
def lamp(b,x,y,z,s=1):
 if 'decor' in sys.argv:
  from club import lamp_mount
  lamp_mount(b,x,y,z,s)
 b.barrel((x,y,z+.03*s),(x,y-.32*s,z+.03*s),.033*s,M.copper,9)
 b.barrel((x,y,z-.31*s),(x,y-.26*s,z),.015*s,M.copper,8)
 b.lathe((x,y-.32*s,z),[(-.04*s,.135*s),(.066*s,.155*s),(.091*s,.1*s),(.145*s,.065*s)],M.gold,14)
 b.ball((x,y-.32*s,z+.26*s),(.151*s,.151*s,.183*s),M.light,16,10)
 b.lathe((x,y-.32*s,z),[(.421*s,.079*s),(.448*s,.047*s),(.493*s,.012*s)],M.gold,14)
def door(b,x,y,z,w=1.15,h=2.45,c=None,ty=0,num=0):
 # Normal faces -Y
 c=M.door if c is None else c
 with b.at((x,y,z)):
  b.box((0,.014,h*.5),(w,.063,h),c)
  for side in [-1,1]:
   b.box((side*(w*.5+.017),-.019,h*.5),(.104,.133,h+.034),M.trim)
   b.box((side*(w*.5+.087),.007,h*.5),(.054,.076,h+.021),M.picket)
  for z1,u,m in [(h+.03,.136,M.trim),(h+.14,.057,M.picket),(h+.2,.089,M.trim)]:b.box((0,-.031,z1),(w+.312,u+.046,u),m)
  for dy,wy in [(h*.23,h*.33),(h*.685,h*.456)]:
   col=M.win if ty and dy>h*.3 else (M.bottle if ty!=3 else M.pane)
   b.box((0,-.02,dy),(w-.206,.027,wy),col)
   for sd in [-1,1]:
    b.box((0,-.041,dy+sd*wy*.5),(w-.169,.04,.039),c)
    b.box((sd*(w-.201)*.5,-.041,dy),(.038,.04,wy),c)
   if dy>h*.3 and ty:
    b.box((0,-.044,dy),(.039,.042,wy),c)
    b.box((0,-.047,dy),(w-.176,.043,.045),c)
  b.box((w*.38,-.052,.927),(.1,.036,.249),M.gold)
  b.ball((w*.38,-.106,.95),.045,M.bright,8,4)
  if num:sign(b,'num'+str(num%9+1),(0,-.079,1.64),.23,.23,thick=.026)
def baluster_column(b,p,h=2.9):
 b.lathe(p,[(0,.125),(.232,.125),(.261,.138),(.287,.12),(.334,.081),(h-.414,.081),(h-.382,.108),(h-.262,.11),(h-.154,.157),(h-.098,.15),(h-.078,.178),(h,.18)],M.door,12)
 for zz in [.26,h-.346,h-.132]:b.col(p[0],p[1],p[2]+zz,p[2]+zz+.04,.133,M.gold,12)
def chair(b,p,rot=0,c=None):
 if not c:c=M.walnut
 with b.at(p,rot):
  for i in [-1,1]:
   for j in [-1,1]:
    b.barrel((i*.206,j*.214,0),(i*.175,j*.188,.438),.019,c,7,.024)
   b.barrel((i*.19,-.205,.186),(i*.19,.205,.186),.014,c,7)
   b.barrel((i*.183,.19,.39),(i*.189,.265,.92),.021,c,7)
   b.ball((i*.19,.265,.924),.026,c,7,4)
  for y in [-.196,.196]:b.barrel((-.186,y,.163),(.186,y,.163),.014,c,7)
  b.box((0,0,.441),(.433,.429,.048),c)
  for x in steps(-.137,.137,5):
   b.barrel((x,.188,.45),(x,.257,.858),.011,c,7)
  b.box((0,.254,.858),(.416,.048,.084),c,rx(-.14))
def palm_set():
 log('Making the winter garden')
 out=[]
 for v in range(9):
  a=B('Kentia • variety '+str(v+1),F)
  tub=v%3==0
  if tub:
   a.lathe((0,0,0),[(.01,.224),(.05,.249),(.08,.243),(.445,.309),(.46,.316),(.53,.309),(.53,.29),(.489,.29)],M.cedar,20)
   for z,r in [(.062,.246),(.31,.289),(.467,.317)]:a.col(0,0,z,z+.033,r,M.iron,20,r+.006)
   for x,y in circle(20):a.barrel((x*.242,y*.242,.06),(x*.31,y*.31,.514),.008,M.joist,5)
   z0=.516
  else:
   a.lathe((0,0,0),[(0,.124),(.035,.148),(.073,.129),(.28,.181),(.313,.191),(.329,.206),(.38,.206),(.381,.181),(.34,.166)],M.terra,20)
   z0=.355
  a.col(0,0,z0-.03,z0,.27 if tub else .169,M.earth,18)
  isBig=v in [1,4,6]
  h0=rand(.25,.46) if isBig else .025
  if isBig:
   a.col(0,0,z0-.03,z0+h0,.074,M.cedar,14,.049)
   for z in np.arange(.005,h0,.042):a.col(0,0,z0+z,z0+z+.015,.076-.02*z/h0,M.joist,12)
  nr=rand(13,18)
  for i in range(round(nr)):
   ang=i*2.399+rand(-.23,.23)
   l=rand(.65,.96)*(1.23 if isBig else .9)
   spread=.81-i/nr*.63
   reach=l*spread;high=l*rand(.58,.93)*(1-spread*.45)*1.57
   tip=rand(.24,.63)*l*(.4+spread)
   u=V((cos(ang),sin(ang),0));w=Z.cross(u)
   def rachis(j):
    return u*(reach*j+.04)+Z*(z0+h0+high*j-tip*j**2.65)+w*(.06*j**2)
   a.tube([rachis(k) for k in steps(0,1,8)],.01,choose([M.leaves[1],M.leaves[2],M.leaves[5]]),5,radii=[.011-.009*k for k in steps(0,1,8)])
   m=choose(M.leaves)
   nleaf=15 if isBig or tub else 11
   for k in steps(.2,.985,nleaf):
    for s in [-1,1]:
     x=rachis(k)+w*s*.002;vec=(rachis(k+.01)-rachis(k)).normalized()
     length=(.067+(.136 if isBig else .097)*sin(k*pi))*rand(.83,1.18)*(1-.59*k**6)
     width=length*rand(.064,.108)
     across=w*s*length*(1.04-.58*k)
     fwd=(u*.44+vec*.59)*length*(.65+k)
     droop=length*rand(.39,1.05)
     rows=[]
     refined='decor' in sys.argv
     for t in ([0,.177,.338,.52,.713,.881,1] if refined else [0,.44,.8,1]):
      p=x+across*t+fwd*t-Z*(droop*t*t-.021*sin(pi*t))
      if refined:
       wide=width*(.205*(1-t)+.041+.85*sin(t*pi)**.71)
       p+=vec*wide*.046*sin(k*94.+t*19.32)
       twist=.39*sin(32.*k+1.69*t+ang)+t*(.41-s*.4)
       side=vec*wide*cos(twist)+Z*wide*sin(twist)
       rows.append([p-side,p+Z*wide*.463,p+side])
      else:
       wide=width*([.24,.95,.56,.01][[0,.44,.8,1].index(t)])
       rows.append([p-vec*wide,p+Z*wide*.24,p+vec*wide])
     a.grid(rows,m if rng.random()>.24 else choose(M.leaves))
  ob=a.finish();ob.location=(0,0,-50);ob.hide_render=True;ob.hide_set(True)
  out.append(ob)
 return out
PLANTS=[]
def plant(x,y,z,s=1,v=None):
 if not PLANTS:PLANTS.extend(palm_set())
 p=choose(PLANTS) if v is None else PLANTS[v]
 o=inst(p,F,(x,y,z),rand(0,TAU),s);o.hide_render=False;o.hide_set(False)
 return o
