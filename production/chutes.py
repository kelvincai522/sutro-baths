from events import *
from scipy.interpolate import interp1d
@lru_cache(None)
def flume(index,velocity=.94,loss=.102):
 base=SLIDES[index]
 x,y,h,a,L=base
 ix=np.arange(-.214,L,.003)
 xx=np.r_[ix,L]
 zz=np.array([bed(h,L,q/L)[1] for q in xx])
 dz=np.gradient(zz,xx)
 d=np.hypot(1.,dz)
 phi=np.arctan(dz)
 # Profile of the rider's centre, offset by seat thickness along the normal.
 u=xx-.116*sin(phi)
 z=zz+.116*cos(phi)
 v=np.sqrt(np.maximum(.447,velocity**2+2.*9.81*(z[0]-z-loss*np.maximum(0.,u-.07))))
 s=np.r_[0,np.cumsum(np.hypot(np.diff(u),np.diff(z)))]
 t=cumulative_trapezoid(1./v,s,initial=0)
 return t-t[-1],u,z,phi/deg,s,v
def incline(index,t):
 tt,xx,zz,theta,d,v=flume(index)
 return [np.interp(t,tt,arr) for arr in (xx,zz,theta,d,v)]
def standtop(b,r,sid,d=-.525):
 base=SLIDES[sid]
 x,y=local2world(base,d,0)
 return stand(b,r,(x,y,base[2]+.02),base[3]/deg+90,'at_rest',(4,-23),manner=.817)
def ladderstep(b,r,sid,ready):
 base=SLIDES[sid]
 x,y,h,a,L=base
 # A rung every 0.56s, with opposite hand and foot launched on alternate beats.
 delta=.58+r.uniform(-.041,.041)
 u=np.clip((b.t-ready)/delta+16,0,16)
 ff=np.linspace(.045,.956,14)
 deckx=np.r_[-1.796,-1.681+.642*ff,-.825,-.563]
 deckz=np.r_[D+.009,D+(h+.14-D)*ff+.023,h+.021,h+.021]
 def at(x,z):
  return np.interp(x,np.arange(17),z)
 def step(hand,side):
  x=u+(0.291 if hand else .0)
  d=1 if side*(1 if not hand else -1)<0 else 2
  i=2*np.floor((x-d+1.0)*.5)+d
  p=np.clip(x-i+1,.0,1.)
  u0=np.maximum(0,i-2);u1=np.maximum(i,0.)
  if hand:u0+=5.48;u1+=5.48
  step=np.sin(pi*p)
  lead=ease(p,0,1)
  pos=mix(at(u0,deckx),at(u1,deckx),lead)
  elev=mix(at(u0,deckz),at(u1,deckz),lead)
  if hand:
   pos=np.where(u0>13,-1.035,pos)
   elev=np.minimum(elev,h+.49)
  return pos-step*(.139 if hand else .118),elev+.095*step
 t=1.-ease(u,12,15.97)
 phase=np.maximum(0,u-.551)
 d=at(phase,deckx)-.365*t-.062*sin(pi*u)**2
 z=at(phase,deckz)+b.s*(.752+.032*cos(2*pi*u)+.136*(1-t))
 sx=.041*sin(pi*u)
 b.put(*local2world(base,d,sx),z,angle=a/deg+90,hip=0)
 b.spine(11.4*t+1,4.*sin(pi*u),3.8*cos(pi*u))
 b.gaze(23.6*t-9.6*(1-t)+5.8*sin(pi*u),5.14*cos(pi*u))
 for s in (-1,1):
  dx,dz=step(False,s)
  lift=at(phase,deckz)
  toe=9.6*t+13.45*np.sin(pi*u)**2
  b.plant(s,v3(.128*s-sx,-dx+d+.114,dz-z),s*2.6,toe,knee=.17)
  dx,dz=step(True,s)
  b.reach(s,v3(s*.291-sx,-dx+d+.036,dz-z+.037),v3(s*.73,1.,-.428),lift=5.1,shrug=4.1,spin=-56.,flex=17.3)
 launch=ready-16*delta
 wx,wy=local2world(base,-1.785,0.)
 before=stand(b.clone(),r,(wx,wy,D),a/deg+90,'at_rest',(1,21))
 before.blend(b,ease(b.t,launch-.761,launch+.081))
 after=standtop(b.clone(),r,sid)
 before.blend(after,ease(b.t,ready-1.4,ready))
 return before
def approach(b,r,sid,ready):
 base=SLIDES[sid]
 if sid>=2:return ladderstep(b,r,sid,ready)
 x0,y0,h,a,L=base
 # Approach from the catwalk.
 x,y=local2world(base,-1.746,0)
 dur=1.822
 pre=stand(b.clone(),r,(x,y,P),a/deg+90,'hip',(1,-7))
 step=Body(b.key,b.t-ready+dur)
 walking(step,r,x,y,P,a/deg+90,1.221/dur,.42)
 step.p[:,2]+=ease(b.t,ready-dur*.613,ready-dur*.377)*(h-P+.019)
 step.t=b.t
 pre.blend(step,ease(b.t,ready-dur-.21,ready-dur+.331))
 pre.blend(standtop(b.clone(),r,sid),ease(b.t,ready-.393,ready+.207))
 return pre
def sitdown(b,r,sid,t0):
 base=SLIDES[sid];x0,y0,h,a,L=base
 t=b.t-t0
 q=ease(t,-2.5,-1.376)
 tip=ease(t,-1.731,-1.264)*ease(t,-.714,-1.081)
 rise=ease(t,-1.4,-.53)
 lean=3.2+33*q-13.9*rise
 b.put(0,0,0,a/deg+90,hip=0.)
 b.spine(lean,1.49*sin(t*2),-3.1*sin(t*3))
 b.gaze(-17.1+.45*lean,2.86*sin(t*4.584),2.73)
 for s in [1,-1]:
  # Deep knee flexion while lowering to sit on the lip.
  up=4.4+109.6*q-4*rise
  bend=7+125.34*q-74*rise
  b.leg(s,up,bend,2.8,toe=32.2*tip+12*rise,twist=5)
  b.arm(s,-7.6+16*q-31.3*rise,14.4+11*q,9.+30*q,4,spin=-16.1,lift=-3.3*q)
 ref=(toes(b,1)+toes(b,-1))*.5
 x=-.327-(ref[:,0]*cos(a)+ref[:,1]*sin(a))
 z=h+.017-ref[:,2]
 x=mix(x,-.367,ease(t,-1.725,-.673))
 z=mix(z,h+.134*b.s,ease(t,-1.634,-.826))
 b.p[:]=v3(*local2world(base,x,0),z)
 return b
def ride(b,r,sid,exit,swim=4.8,landing='up',hands=0):
 base=SLIDES[sid];x0,y0,h,a,L=base
 direction=a/deg+90
 tt,xx,zz,theta,arc,v=flume(sid)
 t0=exit+tt[0]
 full=b.t
 t=full-exit
 tstart=full-t0
 x,z,ang,d,speed=incline(sid,t)
 waiting=ease(tstart,-.556,.0)
 x-=.153*(1-waiting)
 z+=.018*(1-waiting)
 # Rise, launch, transition over the curved toe and water entry.
 flight=np.maximum(t,0)
 vx=v[-1]
 hit=.235
 delay=np.maximum(t-hit,0)
 t0brake=np.minimum(hit,flight)
 x+=vx*t0brake+vx*.279*(1.-np.exp(-delay/.279))+.26*delay
 z=np.where(t<0,z,descent(t,z[-1],0,.26,-.682,.649,-.488,1.39))
 # During flight allow the legs to fall first.
 ready=ease(tstart,-1.1,.107)
 knee=8.2+7.16*pulse(tstart,.524,.341)+28*ease(t,.17,.59)
 lean=(10-17*ready+.315*ang+9.26*ease(t,-.68,-.18)+9.78*ease(t,-.14,.134)-28.*ease(t,.1,.418)+24*ease(t,.586,.81))
 lean+=1.226*sin(full*6.7)
 roll=3.75*sin(t*5.82)+2.97*sin(t*9.86)
 b.put(*local2world(base,x,.016*sin(t*6.85)),z,direction,hip=0)
 b.spine(lean+1.1,4.16*sin(t*6.26),roll)
 b.gaze(-lean*.71-11.7+.13*ang+5.2*sin(t*4.74),4.67*sin(t*4.14),-roll*.36)
 alive(b,r.randint(10,900),gasp=2.1+2.8*pulse(t,-.235,.54),stress=.33+.612*bump(t,.107,.25,.835,1.16))
 for s in [1,-1]:
  offset=np.interp(d+.29*b.s,arc,theta)
  extend=ease(tstart,-.933,.037)
  up=mix(111.23+3*s,90.+offset+4.6,extend)
  bend=mix(52.+s*3.1,knee,extend)
  # Lift through the rounded runout, knees bent, toes free of its rim.
  up+=6.34*pulse(t,-.146,.137)-2.31*ease(tstart,.68,.965)*ease(t,-.01,-.208)+s*2.37*sin(t*7.3)-43*ease(t,.04,.511)
  bend-=5.23*pulse(t,-.127,.167)
  b.leg(s,up,bend,-.6+4.74*ease(t,.128,.49),point=13.-11.*pulse(t,.01,.49)+s*3.16)
  # Hands release the guard and rise at different times.
  released=ease(tstart,.074+s*.062,.718+s*.185)
  if hands==2:liftarm=(125 if s>0 else 96)
  elif hands==1:liftarm=(37 if s>0 else 136)
  else:liftarm=(46 if s>0 else 65)
  ab=mix(27.,liftarm,released)+s*5.28*sin(t*6.13)
  ad=mix(39.,(16 if hands==0 else 40)+8.2*sin(t*6.1),released)
  elbow=15.64+11.4*sin(t*5.442)+17*ease(t,-.07,.17)
  b.arm(s,ab-45*ease(t,.087,.571),elbow,ad,-11+17.8*sin(t*4.41),spin=-27.1,flick=9*sin(t*4),lift=2.+12.78*released,shrug=3+8.7*released)
  grip=b.clone()
  spread=.422 if sid>=2 else .517
  grip.reach(s,v3(spread*s,-.034,.116+.03*sin(full*3.3)),v3(s*.91,.54,.02),spin=-46,flex=15)
  part=slice(6,10) if s>0 else slice(13,17)
  b.blend(grip,1.-ease(tstart,.045,.341),include=part,root=False)
 approach0=approach(b.clone(),r,sid,t0-3.24)
 sit0=sitdown(b.clone(),r,sid,t0)
 approach0.blend(sit0,ease(tstart,-2.811,-2.085))
 approach0.blend(b,ease(tstart,-1.25,-.625))
 b=approach0
 # Settle each heel onto the metal bed through the transition from squat to seated.
 alpha=ease(tstart,-1.91,-1.604)*ease(tstart,-.077,-.341)
 for side in [1,-1]:
  xo,yo,ht,az,len0=base
  for i in range(4):
   ankle=b.point(12 if side==1 else 19)
   toe=toes(b,side)
   def gap(p):
    dx=(p[:,0]-xo)*cos(az)+(p[:,1]-yo)*sin(az)
    return p[:,2]-np.interp(dx,xx,zz)+.116
   off=np.maximum(.077*b.s-gap(ankle),.024*b.s-gap(toe))
   up=np.clip(off*86,-.0,14)*alpha
   for k in [10,11,12]:
    n=k+(7 if side<0 else 0)
    b.Q[:,n]=Rx(-up)@b.Q[:,n]
 # Float up with a short sputter, then swim out of the fall line.
 origin=L+vx*(hit+.279)+.263
 x,y=local2world(base,origin,0)
 ex,ey=local2world(base,origin+swim*.702,(1.0 if sid%2==0 else -1.0)*swim*.659)
 after=lap(b.clone(),r,(x,y),(ex,ey),exit+1.467,exit+1.467+swim/.652,stroke='slow',rate=2.037)
 b.blend(after,ease(t,.48,1.133))
 return b
def ride_times(exit):
 return ranges([(0,exit-17,6),(max(0,exit-17),exit-2.5,1),(exit-2.5,exit+.833,.39),(exit+.833,min(60,exit+11),1),(min(60,exit+11),60,5)])
if __name__=='__main__':
 s=[]
 for sid,ex,k,hand in [(1,30.048,'bm09',1),(5,47.108,'bm04',2)]:
  t=ride_times(ex)
  b=Body(k,t)
  b=ride(b,random.Random(100+sid),sid,ex,hands=hand)
  q0=ex+flume(sid)[0][0]
  print(sid,'start',q0,'speed',flume(sid)[5][-1])
  examine(b)
  for p in [lambda b:toes(b,1),lambda b:b.p,lambda b:mouth(b)]:print(impact(b,p,ex-.4))
  s.append((b,dict(seed=78+sid)))
 dump('slides',s)
