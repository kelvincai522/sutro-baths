from motion import *
def gestures(t,r,action=None):
 # Activity separated by pauses, so the whole crowd never moves in unison.
 start=min(t)-r.uniform(.5,7.1)
 b=t*0
 while start<max(t):
  t0=start;t1=t0+r.uniform(.53,1.05);t2=t1+r.uniform(.4,2.63);t3=t2+r.uniform(.52,1.11)
  b+=bump(t,t0,t1,t2,t3)
  start=t3+r.uniform(4.2,15.5)
 if action:
  a,b1=action
  return bump(t,a-.8,a,b1,b1+.74)
 return b
def life(t,r,scale=1):
 xs=np.arange(-10,71,2.865)
 steps=[r.uniform(-.85,.85) for _ in xs]
 return PchipInterpolator(xs,steps)(t)*scale
def nods(t,r):
 phase=r.uniform(-2,0)
 nod=t*0;turn=t*0
 while phase<max(t)+.5:
  nod+=pulse(t,phase,.141)*r.uniform(2.,6.8)
  if r.random()<.44:nod+=pulse(t,phase+.372,.143)*r.uniform(1.6,4.7)
  phase+=r.uniform(3.,9.3)
 return nod
def resting_legs(b,splay,s,shift,hip,offset,stag,z,sway):
 # Root shifts are independent of planted feet.
 for s in [-1,1]:
  dx=s*splay-shift
  dy=offset+s*.5*stag
  b.plant(s,v3(dx,dy,-hip),s*8.36+sway,knee=.046)
def alive(b,seed=193,speak=0,blink=1,gasp=0,stress=0):
 r=random.Random(seed*1003+7459)
 t=b.t;phase=r.uniform(-5.6,0)
 bl=t*0
 while phase<61:
  bl+=bump(t,phase,phase+.074,phase+.096,phase+.187)
  phase+=r.uniform(2.56,6.85)
 j0=life(t,r,1.22)
 u=life(t,r,14)
 tw=life(t,r,2.)
 speech=np.maximum(.0,.48+.35*sin(t*23.14+j0*5)+.26*sin(t*16.1+tw*5))
 b.face(lid=np.clip(bl*blink+stress,0,1),jaw=.076+3.94*speech*speak+gasp,look=u,lift=tw)
 return b
def stand(b,r,loc=(0,0,0),a=0,pose='at_rest',gaze=(0,-7),gesture=None,side=None,manner=1,turnto=None,breath=1,event=None,barheight=1.031):
 t=b.t;phase=r.uniform(0,8)
 spin=r.choice([1,-1]) if not side else side
 sway=life(t,r,1)*manner
 v=life(t,r,1)
 active=gestures(t,r,gesture) if pose in ('point','speak','wave','explain','signal','shade') else t*0
 B=life(t,r,.61)+.5*sin(1.383*t+phase)
 inhale=sin((t+phase)*r.uniform(1.365,1.832))
 lean=r.uniform(-1.,3.5)+.56*inhale+.7*B
 flex=r.uniform(-1.7,2.7)+2.54*sway
 tilt=sway*1.67
 waist=r.uniform(-3.0,3.)
 twist=1.34*v+spin*3.7*active+life(t,r,3.21)*manner
 x=.026*sway+r.uniform(-.012,.012)
 if pose=='rail':lean+=10.48+(1.031-barheight)*52.
 splay=b.s*r.uniform(.116,.161) if not b.f else b.s*r.uniform(.092,.123)
 shift=x*b.s
 stagger=b.s*r.uniform(-.13,.13)
 hip=b.hip+b.s*(-.012-.76*abs(x)**1.6-.21*abs(stagger)**1.4+.002*inhale)
 b.put(*loc,angle=a,dx=shift,hip=hip)
 b.spine(lean,twist,flex,waist,-tilt,0)
 resting_legs(b,splay,spin,shift,hip,-.004*b.s,stagger,loc[2],waist)
 face,look=gaze
 if turnto:face=face+life(t,r,turnto)
 face=face+(12 if pose!='rail' else 8.66)*life(t,r)*manner
 look=look+life(t,r,5.7)*manner-nods(t,r)*(1 if pose in ('speak','explain','listen','wave') else .38)*manner
 if event:
  start,stop,yaw=event
  rx=bump(t,start-.64,start,stop,stop+1.15)
  face=mix(face,yaw,rx)
  look=mix(look, -7.2-13*ease(t,start+.34,start+1.4)+4*ease(t,start+1.49,stop),rx)
 b.gaze(look+lean,face-twist*.63-waist*.59,life(t,r,3.21)-tilt*.5)
 for s in [1,-1]:
  # Resting palms at the sides, with a separate reach for each hand.
  wide=(15.8 if b.suit else 11.1) if b.f else (6.8 if b.suit else 5.1)
  b.arm(s,-4.8+r.uniform(-4,1.5)+.8*B,r.uniform(9,15)+1.52*v,wide-s*flex*.5+r.uniform(-.65,1.4),-10+3*v,2.4+4*s*B,-1.83,1.3,lift=inhale*.71,shrug=.412*inhale)
  which=pose
  if pose in ('point','speak','wave','explain','signal','shade','hip','lapel','bow') and s!=spin:which='at_rest' if pose!='bow' else 'bow'
  if which in ('point','speak','wave','explain','signal','shade'):
   swing=-3.0;open=wide;twist=-10;bend=13;lift=.5
   if which in ('point','signal'):
    b.arm(s,mix(swing,67.2+3.7*B,active),mix(bend,7.5,active),mix(open,11.5+4*v,active),mix(twist,8.,active),-s*0.-62*active,-1-5*active,2,lift=7.8*active,shrug=15*active)
   if which=='wave':
    b.arm(s,mix(swing,104,active),mix(bend,48+9*sin(9*t+phase),active),mix(open,47+7*B,active),mix(twist,-47,active),-64*active,-3+14*cos(8.*t+phase)*active,4+4*B,lift=18*active)
   if which=='shade':
    b.arm(s,mix(swing,61,active),mix(bend,116,active),mix(open,26,active),mix(twist,-36,active),-61*active,-10+8*B*active,-7,lift=7*active,shrug=14*active)
   if which in ('speak','explain'):
    b.arm(s,mix(swing,11+5*B,active),mix(bend,69+10*sin(6.12*t+phase)+6*v,active),mix(open,13+6*B,active),mix(twist,-24+11*v,active),49*active,-2+8*sin(4.7*t+phase)*active,-3*B,lift=3.7*active,shrug=4*active)
  if which in ('hip','hips'):
   b.reach(s,b.s*v3(.204*s,-.096,.128+.004*B),v3(s,1.28,.0),shrug=-4,spin=5,flex=-31)
  if which=='back':
   b.reach(s,b.s*v3(.102*s,.183,.067+.004*B),v3(s,.13,-1),shrug=-8,spin=18,flex=9)
  if which in ('bow','fold','lapel'):
   if which=='bow':pt=v3(s*.074,-.227,.096+.006*B)
   if which=='fold':pt=v3(-.081*s,-.218,.238+s*spin*.043+.005*B)
   if which=='lapel':pt=v3(.082*s,-.211,.406+.009*B)
   b.reach(s,b.s*pt,v3(s*.67,.17,-1),shrug=10,spin=-11,flex=-1)
  if which=='rail':
   # Contact the cap rail or pipe with the fingers curling beyond the edge.
   distance=.39;zrail=barheight
   if loc[2]==P:
    if loc[1]>79.6 and loc[0]<23.4:distance=loc[1]-81.29
    elif loc[1]>79.64 and loc[0]<=46.8:distance=loc[1]-79.632;zrail=.985
    elif a==-90:distance=loc[0]-46.843-.109
    elif a==180:distance=3.221-loc[1]-.109
   elif barheight==.85:distance=loc[0]-46.843-.061
   elif loc[1]<23.:distance=loc[1]-22.127
   else:
    y0=DIVIDERS[abs(DIVIDERS-loc[1]).argmin()]
    distance=loc[1]-y0+.188
   if barheight==.862:
    pose_hand=Ry(s*7.)@Rx(-71.)@Rz(-s*67.)
    wrist_forward=distance-.037
    wrist_high=zrail+(.074 if not b.f else .070)
   else:
    pose_hand=Ry(s*5.12)@Rx(-86.56)@Rz(-s*63.69)
    wrist_forward=distance+.012
    wrist_high=zrail+(.0672 if not b.f else .0645)
   b.reach(s,v3(.214*s-shift,-wrist_forward,wrist_high-hip),v3(.75*s,.29,-1.),lift=-3.2,shrug=10,spin=-58,hand=pose_hand)
 return alive(b,r.randint(5,14697),active if pose in ('speak','explain') else 0)
def sit(b,r,loc=(0,0,.435),a=0,pose='lap',gaze=(0,-14),event=None,manner=1):
 t=b.t
 phase=r.uniform(-5,5)
 lean=r.uniform(2.,17.)+life(t,r,3.6)*manner+.76*sin((phase+t)*1.61)
 turn=life(t,r,3.07)+r.uniform(-6,6)
 sway=life(t,r,1.46)*manner
 x,y,z=loc
 b.put(x,y,z,a,hip=.113*b.s,dy=.0)
 b.spine(lean,turn,sway)
 yaw,pitch=gaze
 face=yaw-turn*.68+life(t,r,14)*manner
 look=pitch+lean+life(t,r,5)*manner-nods(t,r)*.57*manner
 if event:
  start,stop,x=event
  m=bump(t,start-.75,start,stop,stop+1.29)
  face=mix(face,x,m)
  look=mix(look,-9+lean-13*ease(t,start+.25,start+1.38),m)
 b.gaze(look,face,life(t,r,2.1))
 splay=r.uniform(2.,6.5) if not b.f else r.uniform(-4.,1.)
 stag=r.uniform(-6,6)
 for s in [1,-1]:
  b.leg(s,88+s*.6,86+s*stag,1,3,splay,yaw=splay+3.7)
  # thigh yaw applied to entire leg
  for k in [10,11,12]:
   j=k if s>0 else k+7
   b.Q[:,j]=Rz(s*splay)@b.Q[:,j]
  mv0=life(t,r,.01)
  if pose=='arms':
   b.reach(s,b.s*v3(-s*.08,-.279,.241+s*.047+mv0),v3(s*.94,.4,-1),shrug=13,spin=-3)
  elif pose=='edge':
   b.arm(s,-8-lean*.74,14,8.7 if not b.f else 15,4,-4)
  else:
   ext=r.uniform(.285,.373)
   b.reach(s,b.s*v3(s*(.151 if not b.f else .135),-ext,(.155 if not b.f else .214)+mv0),v3(s*.82,.6,-1),spin=-66,flex=-23,shrug=6.7)
 return alive(b,r.randint(5,14697))
def walking(b,r,x=0,y=0,z=0,a=0,speed=1.014,phase=0,gaze=-6):
 # Feet stay fixed in ground coordinates through the stance, then roll off the toe.
 t=b.t
 stride=(1.142 if b.f else 1.27)*b.s*np.sqrt(speed)
 period=stride/speed
 c=t/period+phase
 sine=sin(2*pi*c);w=2*pi*c
 turn=-5.2*cos(w-.17);pelvis=5.6*cos(w)
 shift=.04*sin(w-.15)
 hip=b.hip+b.s*(-.043-.019*cos(2*w-.66))
 b.put(x,y,z,a,dx=shift,dy=-speed*t,hip=hip)
 b.spine(3.-.5*cos(2*w-.51),turn-pelvis,-1.48*sine,pelvis,-1.23*sine)
 b.gaze(-4.2+1.39*cos(2*w-.63),gaze-turn*.78+life(t,r,9),1.31*sine)
 for s in [1,-1]:
  u=(c+(.5 if s<0 else 0))%1
  dy=cycle(u,[(0,-.239),(.13,-.109),(.31,.071),(.49,.251),(.58,.319),(.654,.286),(.767,.073),(.865,-.17),(.94,-.275)])*stride
  toe=cycle(u,[(0,-13),(.092,0),(.22,0),(.372,0),(.47,18),(.57,46),(.654,54),(.73,26),(.86,-3),(.95,-15)])
  lift=cycle(u,[(0,.013),(.082,0),(.24,0),(.371,0),(.47,.054),(.57,.134),(.65,.172),(.72,.127),(.82,.049),(.92,.032),(.98,.021)])*b.s
  b.plant(s,v3(.077*s*b.s-shift,dy,lift-hip),s*4.7,toe,knee=.024)
  b.arm(s,-4.-s*19.3*cos(w-.175),22-s*5.2*cos(w-.4),10.5 if b.f else 6.9,-13.3,5,-2,2,lift=1.2*sin(w))
 return b
if __name__=='__main__':
 actors=[];r=random.Random(43)
 for i in range(6):
  for j,kinds in enumerate([['bm00','bf01','bm02','bf03','bm04','bf00'],['sm00','sf01','sm02','sf03','sm04','sf00'],['sm01','sf04','sm03','sf02','sm05','sf05'],['bm01','bf03','sm03','sf02','sm05','bf02']]):
   b=Body(kinds[i],frames(0,3,1))
   p=((i-2.5)*.86,j*4,.423 if j==2 else 0)
   if j==0 or j==1:
    pose=[['hips','speak','back','bow','at_rest','point'],['fold','at_rest','hip','lapel','rail','wave']][j][i]
    stand(b,r,p,[32,-8,0,-42,14,37][i],pose,(0,-1),(.1,2.))
   elif j==2:sit(b,r,p,[32,-17,0,12,67,37][i],['lap','lap','arms','edge','lap','arms'][i])
   elif j==3:walking(b,r,*p,30 if i%2 else -2,phase=i*.179)
   actors.append((b,dict(seed=i+1+j*42)))
 dump('fitcast',actors)
