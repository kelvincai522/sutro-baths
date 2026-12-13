"""Water choreography. Position, orientation and water-contact samples are generated together."""
from patrons import *
def line(x,y,a,distance,side=0):
 return x+sin(a*deg)*distance+cos(a*deg)*side,y-cos(a*deg)*distance+sin(a*deg)*side
def offset_xz(b,pos):
 return mv(b.world,pos)
def mouth(b):
 return b.point(5,np.array([0,-.124,.013])*b.s)
def elevate(b,ht,part=mouth):
 b.p[:,2]+=ht-part(b)[:,2]
def tread(b,r,x=0,y=0,a=0,gaze=0,depth=.065,rate=1.535,energy=1.):
 # Eggbeater and sculling. Irregular buoyancy, a slow change of heading and a breath.
 t=b.t
 phase=r.random();period=r.uniform(.87,1.124)*rate
 c=t/period+phase+.034*sin(t*1.37+phase)
 anim=life(t,r)
 w=2*pi*c
 b.put(x,y,0,a+3.14*sin(w)+9*anim,dx=.044*sin(w)+.063*life(t,r),dy=.08*anim,pitch=14.3+5.*cos(w)+4.*anim,roll=4.1*sin(w))
 b.spine(-5.6+2.3*cos(w),-5.42*sin(w),2.71*sin(w))
 b.gaze(12+3.89*cos(w)+life(t,r,4.1),gaze+9.*anim+5.27*sin(w),-3.34*sin(w))
 for s in [1,-1]:
  # Palms tracing a shallow figure eight.
  g=w+pi*.14*s
  q=sin(g)
  off=v3((.176+.127*q)*s,-.273+.107*q,-.094+.049*cos(g*2))*b.s
  b.reach(s,b.loc(7 if s>0 else 14)+off,v3(.75*s,.76,-.492),lift=3+1.79*cos(g),shrug=5.9,spin=-71+29*q,flex=-14+12.7*cos(g))
  b.leg(s,42+s*19.4*cos(w-.7),76+s*31.6*sin(w-.6),16+6.7*s*sin(w),twist=18.1,point=19.)
 height=depth+(.031*sin(w+1.9)+.013*sin(2*w+.31)+.017*anim)*energy
 elevate(b,height)
 return alive(b,r.randint(1,991),bump(t,3,4,5,6)*.37,stress=.27,gasp=.23+1.04*(.5+.5*sin(w)))
def breast(b,r,x=0,y=0,a=0,c=None,headup=False,strength=1.):
 # One recovery, one paired pull, one kick, then a glide.
 t=b.t
 if c is None:c=t/r.uniform(1.57,2.17)+r.random()
 q=(c%1);push=pulse(q,.298,.122);tuck=pulse(q,.439,.124);rise=pulse(q,.33,.171)
 yaw=life(t,r)
 b.put(x,y,0,a,pitch=(72 if headup else 78)-rise*9.74,roll=1.53*sin(2*pi*c)+1.94*yaw)
 b.spine(-7.41-7.53*rise,yaw*3.,sin(2*pi*c))
 b.gaze((40 if headup else 25)+16.7*rise,4.9*yaw,1.5*yaw)
 for s in [1,-1]:
  phase=q+s*.004
  p=cycle(phase,[(0,(-.083,-.069,.502)),(.093,(.018,-.116,.476)),(.211,(.227,-.249,.313)),(.29,(.182,-.342,.128)),(.374,(-.039,-.269,.097)),(.437,(-.147,-.234,.137)),(.535,(-.153,-.171,.351)),(.622,(-.137,-.104,.486)),(.748,(-.116,-.06,.504)),(.891,(-.104,-.054,.504))])
  lift=19.6-14.*pulse(q,.309,.133)
  bend=6.2+9.82*push
  b.collar(s,lift,bend)
  # Overhead, the shoulder rises toward the ear. Elbows stay out during the catch.
  target=b.loc(7 if s>0 else 14)+mv(b.Q[:,3],p*b.s*v3(s,1,1))
  pole=mv(b.Q[:,3],v3(s*(.81+.175*tuck),.39,-.21-.61*push))
  b.reach(s,target,pole,lift=lift,shrug=bend,spin=-11-42*push+22*tuck,flex=4+24*tuck)
  knee=cycle(phase,[(0,4),(.176,8),(.328,61),(.423,108),(.502,104),(.61,42),(.728,6),(.84,3)])
  up=cycle(phase,[(0,2),(.22,5),(.355,38),(.455,51),(.552,41),(.685,10),(.784,2)])
  open_=cycle(phase,[(0,0),(.19,4),(.38,14),(.5,23),(.635,18),(.735,1),(.831,-1.5)])
  b.leg(s,up,knee,open_,twist=-23*tuck,point=29-41*tuck)
 elevate(b,(.056 if headup else -.063)+(.048 if headup else .157)*rise+.009*yaw)
 return alive(b,r.randint(1,7295),stress=.31+.55*(1-rise),gasp=3.34*rise)
def overarm(b,r,x=0,y=0,a=0,c=None):
 # Alternating double-overarm stroke with a single scissors kick.
 t=b.t
 if c is None:c=t/r.uniform(1.26,1.73)+r.random()
 w=c*2*pi
 reach=sin(w+.8)
 roll=-23.*sin(w+1.536)
 inhale=pulse(c%1,.748,.151)
 b.put(x,y,0,a,pitch=75.78+2.96*sin(2*w),roll=roll)
 b.spine(-8.1+2.14*sin(2*w+.25),-6.23*cos(w),6.45*sin(w+.6))
 b.gaze(42.9+12*inhale,-14*cos(w)+19.4*inhale,3.44*sin(w))
 for s in [1,-1]:
  u=(c+(.5 if s<0 else 0))%1
  p=cycle(u,[(0,(-.002,-.141,.481)),(.111,(.03,-.273,.406)),(.206,(-.027,-.381,.245)),(.337,(-.091,-.402,-.044)),(.437,(-.062,-.336,-.296)),(.533,(.026,-.161,-.456)),(.599,(.074,-.031,-.479)),(.686,(.201,.114,-.307)),(.788,(.297,.138,-.032)),(.86,(.242,.114,.163)),(.93,(.149,.084,.391)),(.968,(.058,-.043,.485))])
  lift=cycle(u,[(0,16.1),(.27,9.8),(.49,2.1),(.66,3.85),(.84,10.1)])
  shrug=cycle(u,[(0,14),(.18,13),(.46,1.42),(.651,-4),(.81,2.11)])
  b.collar(s,lift,shrug)
  sh=b.loc(7 if s>0 else 14)
  target=sh+mv(b.Q[:,3],p*v3(s,1,1)*b.s)
  pp=cycle(u,[(0,(.82,.47,.19)),(.251,(.79,.25,.19)),(.47,(.61,.55,-.33)),(.61,(.68,.71,-.26)),(.752,(.312,1.1,.104)),(.91,(.478,.79,.34))])
  pole=mv(b.Q[:,3],pp*v3(s,1,1))
  spin=cycle(u,[(0,-32),(.27,-24),(.561,-7),(.683,29),(.824,37),(.94,5)])
  b.reach(s,target,pole,lift,shrug,spin=spin,flex=15+7.3*sin(2*pi*u))
  drive=pulse(c%1,.55,.146)
  b.leg(s,6.+s*(28*drive+4.98*cos(w+.17)),11+pulse(c%1,.513,.112)*(31.3+17.6*s)+4.36*s*cos(w-.84),3+14*drive,twist=4+5.7*sin(w),point=24-11*drive)
 elevate(b,.026+.027*cos(2*w+1.45)+.035*inhale)
 return alive(b,r.randint(5,712),stress=.626-.306*inhale,gasp=.42+2.32*inhale)
def velocity(t,a,b,ac=.95,dc=1.15):
 # Distance travelled with smooth acceleration, cruise and gentle deceleration.
 u=np.clip(t-a,0,ac)/ac
 v=np.clip(b-t,0,dc)/dc
 return np.where(t<a+ac,ac*(u**3-.5*u**4),np.where(t>b-dc,(b-a)-.5*ac-.5*dc-dc*(v**3-.5*v**4),t-a-.5*ac))
def lap(b,r,start,end,launch,arrive,stroke='breast',rate=1.88,face=0):
 x,y=start;X,Y=end
 a=np.arctan2(X-x,y-Y)/deg
 p=b.t
 c=(p-launch)/rate+r.random()
 distance=np.hypot(X-x,Y-y)
 v=velocity(p,launch,arrive)
 q=v/(arrive-launch-1.05)
 wave=bump(p,launch,launch+1.3,arrive-1.35,arrive)
 d=distance*q+(.093 if stroke=='breast' else .052)*sin(2*pi*c+2.12)*wave
 xx,yy=line(x,y,a,d,.128*sin(q*2*pi)*wave)
 tread(b,r,xx,yy,a+face*(1-wave))
 if stroke=='overarm':main=overarm(b.clone(),r,xx,yy,a,c)
 else:main=breast(b.clone(),r,xx,yy,a,c,headup=stroke=='slow')
 b.blend(main,bump(p,launch-.18,launch+.977,arrive-1.13,arrive+.1))
 return b
def examine(b):
 # Angular change per sample, hands & head extents.
 d=np.diff(b.t).clip(.0001)
 q=qsmooth(b.local())
 ang=2*np.arccos(np.clip(abs((q[:-1]*q[1:]).sum(-1)),0,1))/deg/d[:,None]/24
 print('Max angular step',ang.max().round(2),'deg per frame',np.unravel_index(ang.argmax(),ang.shape),'time',b.t[ang.max(1).argmax()])
 for k in [5,9,16,12,19]:
  p=b.point(k);z=p[:,2]
  print(k,tuple(np.round([min(z),max(z)],3)),'speed',np.max(np.linalg.norm(np.diff(p,axis=0),axis=-1)/d).round(2))
if __name__=='__main__':
 s=[]
 for i,fn in enumerate([tread,breast,overarm]):
  key=('bf01','bm03','bm00')[i]
  b=Body(key,frames(0,4,1))
  r=random.Random(716)
  fn(b,r,x=(i-1)*2.1,y=0,a=32)
  examine(b)
  s.append((b,dict(seed=118+i)))
 dump('pooltest',s)
