from aquatic import *
from scipy.interpolate import CubicHermiteSpline
from scipy.integrate import cumulative_trapezoid
from scipy.optimize import brentq

def descent(t,initial,vz,tm,zlow,tlow,zend,tend):
 # Ballistic travel above the surface and a water-braked curved trajectory beneath.
 z=initial+vz*t-4.905*t**2
 u=CubicHermiteSpline([tm,tlow,tend],[initial+vz*tm-4.905*tm**2,zlow,zend],[vz-9.81*tm,0,.43])
 return np.where(t<tm,z,u(t.clip(tm,tend)))
def finger(b,s):
 j=9 if s>0 else 16
 return b.point(j,b.B[j]*1.45)
def toes(b,s):
 j=12 if s>0 else 19
 return b.point(j,(0,-.172*b.s,-b.h0*.69))
def impact(b,part,start):
 t=b.t
 q=part(b)
 k=np.where((t[1:]>start)&(q[1:,2]<0)&(q[:-1,2]>=0))[0]
 if not len(k):return None
 i=k[0];u=-q[i,2]/(q[i+1,2]-q[i,2])
 return (mix(t[i],t[i+1],u),mix(q[i],q[i+1],u))
def dive(b,r,board,launch,speed=3.284,vz=2.764,swim=7.7,swan=False):
 x,y,h,a,L=BOARDS[board]
 direction=a/deg+90
 t=b.t-launch
 # An unhurried walk out to the tip is followed by a balancing pause, countermovement and push-off.
 onset=launch-5.74;pause=launch-2.564
 def timing(pairs):return keys(t,pairs)
 lift=timing([(-3.62,2),(-2.45,3),(-1.38,78),(-.883,106),(-.491,-19),(-.332,-41),(-.155,25),(-.008,116),(.131,156),(.384,172),(.861,174),(1.422,171)])
 elbows=timing([(-3,16),(-2.3,13),(-1.21,5),(-.52,15),(-.287,28),(-.081,13),(.171,6),(.58,3),(1.55,5)])
 wing=timing([(-3,6),(-2.2,8.2),(-1.2,27),(-.834,23),(-.34,13),(-.1,14),(.09,10),(.426,4.6),(.693,1.34),(1.35,.72)])
 shrug=timing([(-3,1),(-1.1,8),(-.321,-4),(-.07,12),(.3,9),(.58,11),(1.45,13)])
 rise=timing([(-3,0),(-1.161,7),(-.426,-3),(-.118,5),(.1,14),(.52,19.94),(1.35,19.79)])
 crouch=timing([(-3.15,5.),(-1.6,1.4),(-.873,1.2),(-.269,77.),(-.208,72.),(-.069,28.),(.009,3.4),(.33,1.5),(.88,.43),(1.4,3.7)])
 thigh=timing([(-2.7,2),(-1.32,1),(-.845,1.3),(-.267,50),(-.204,48),(-.081,20),(-.011,1),(.14,-2),(.363,-.5),(.542,1),(.928,0),(1.472,2)])
 ankle=timing([(-2.45,0),(-1.15,0),(-.773,0),(-.23,1),(-.114,11.15),(.016,51.12),(.216,55),(.65,52.1),(1.6,45)])
 fwd=timing([(-2.54,0.),(-1.74,-2.),(-.969,2.6),(-.364,6.4),(-.174,9.67),(-.057,17.4),(0,25.75),(.283,64.8),(.511,96.3),(.827,144.8),(.996,151.),(1.211,122.3),(1.512,88),(1.869,69),(2.247,67)])
 lumbar=timing([(-2.47,3),(-1.138,-3),(-.724,2.9),(-.291,31.3),(-.242,29),(-.053,2),(.152,-5.4),(.48,-2.41),(.731,2.6),(.912,1.6),(1.161,-4.5),(1.768,-9.3)])
 head=timing([(-3.07,-14),(-1.5,-8),(-.786,-2),(-.284,20),(-.082,13),(.165,11),(.496,18),(.746,1),(.921,-4),(1.23,9),(1.776,19)])
 if swan:
  lift=timing([(-3.4,16),(-2.25,22),(-1.73,19),(-.868,18),(-.401,-12),(-.231,-6),(-.002,68),(.195,85),(.414,92),(.626,122),(.854,165),(1.084,174),(1.633,169)])
  elbows=timing([(-3,18),(-1.34,9),(-.831,5),(-.284,18),(-.081,7),(.185,5),(.733,3),(1.18,4.21),(1.633,6)])
  wing=timing([(-2.97,6),(-2.48,7.5),(-1.94,24),(-1.18,68.3),(-.853,74.5),(-.321,17),(-.12,31),(.085,61),(.313,82.5),(.485,78.3),(.687,55.2),(.955,6.16),(1.107,.27),(1.613,1.02)])
  shrug=timing([(-3,2),(-1.1,6),(-.353,-4),(-.101,3),(.319,-4),(.545,-1),(.794,7),(1.083,12),(1.644,11)])
  rise=timing([(-3,0),(-1.14,10),(-.382,-1),(-.018,7.2),(.311,7.4),(.79,14.6),(1.064,20.67),(1.612,19.92)])
  fwd=timing([(-2.57,2.7),(-1.766,.4),(-.877,-.48),(-.302,8),(-.178,10),(-.061,15.21),(0,21.65),(.264,54.54),(.483,83.07),(.764,118.18),(.966,143.45),(1.163,160.93),(1.29,161.24),(1.46,128.38),(1.756,87),(2.057,67),(2.571,69)])
  lumbar=timing([(-2.47,3),(-1.11,-4),(-.68,8.2),(-.27,34),(-.116,14),(.046,-5.4),(.32,-16),(.45,-14.6),(.633,-6.47),(.871,3.48),(1.129,.41),(1.416,-3.37),(1.732,-14.1),(2.328,-4)])
  head=timing([(-2.86,-21),(-1.52,-10),(-.76,3),(-.293,16.),(-.042,11),(.197,15),(.385,14),(.515,21),(.696,15),(.905,3),(1.172,-6),(1.381,-2),(1.876,16.)])
 b.put(0,0,0,direction,pitch=fwd,hip=0)
 b.spine(lumbar,.75*sin(t*2.24),1.1*sin(t*1.96))
 b.gaze(head,2.5*sin(t*2.14),-1.62*sin(t*3.3))
 alive(b,r.randrange(300),stress=.91*ease(t,.6,.858),gasp=.74*pulse(t,-1.15,.27))
 for s in [1,-1]:
  b.arm(s,lift+.784*s,elbows,wing,lift*.016,-8.-18*ease(t,-.162,.47),-.85,1.72,rise,shrug)
  b.leg(s,thigh+s*1.8*pulse(t,.445,.246),crouch,-2.5,ankle-fwd*(1.-ease(t,0,.146)),twist=1)
 # Key the lower-body pivot about the balls of the feet, then arc from its precise release position.
 tip=(toes(b,1)+toes(b,-1))*.5
 runup=L-.068-tip[:,0]*cos(a)-tip[:,1]*sin(a)
 high=h+.016-tip[:,2]
 u0=np.interp(0,t,runup);z0=np.interp(0,t,high)
 tm=(vz+math.sqrt(vz*vz+2*9.81*(z0-.042)))/9.81
 pull=tm+.014
 high2=descent(t,z0,vz,pull,-1.134,pull+.44,-.481,pull+1.178)
 onset2=pull+.15
 forward=u0+speed*np.minimum(t,pull)
 u=np.maximum(t-pull,0.)
 forward+=speed*.399*(1.-np.exp(-u/.399))+.46*u+(.519*u-.519*.858*(1.-np.exp(-u/.858)))
 k=np.searchsorted(t,0.)
 dist=np.where(t>0,forward,runup)
 # A short board deflection is shared by the rig and the plank.
 high-=recoil(t,board)
 b.p[:]=v3(*local2world(BOARDS[board],dist,0),np.where(t>0,high2,high))
 # Approach along plank, then settle at the end.
 landing=launch-2.54
 walkstart=launch-6.252
 run=L-.665
 pace=run/(landing-walkstart)
 walk=Body(b.key,b.t-walkstart)
 wx,wy=local2world(BOARDS[board],.45,0)
 walking(walk,r,wx,wy,h+.012,direction,pace,phase=.79,gaze=0)
 walk.t=b.t
 wait=b.clone()
 stand(wait,r,(wx,wy,h+.011),direction,'at_rest',(2,-7),manner=.53)
 wait.blend(walk,ease(t,walkstart-launch-.231,walkstart-launch+.245))
 wait.blend(b,ease(t,landing-launch-.258,landing-launch+.202))
 b=wait
 # Break the surface after gliding and slow to an easy stroke.
 settle=launch+pull+1.225
 mx=u0+speed*pull+speed*.385+.89
 xx,yy=local2world(BOARDS[board],mx,0)
 ex,ey=local2world(BOARDS[board],mx+swim,0)
 after=lap(b.clone(),r,(xx,yy),(ex,ey),settle-.71,settle+swim/.913,'overarm',1.781,face=14)
 b.blend(after,ease(t,pull+.694,pull+1.494))
 return b
def recoil(t,board=1):
 return (.089 if board<4 else .056)*(pulse(t,-.135,.113)-.422*sin(np.maximum(t+.026,0)*27)*np.exp(-np.maximum(t+.026,0)*5.27))
def event_times(launch):
 return ranges([(0,launch-6.84,8),(launch-6.84,launch-.98,1),(launch-.98,launch+1.496,.33),(launch+1.496,launch+11,1),(launch+11,60,5)])
if __name__=='__main__':
 b=Body('bm00',event_times(16.44))
 b=dive(b,random.Random(844),1,16.44)
 for p in [lambda b:finger(b,1),lambda b:mouth(b),lambda b:b.p,lambda b:toes(b,1)]:print(impact(b,p,16.44))
 examine(b)
 print('  t       x    z    speedXZ     fingerZ toeZ')
 for j in range(0,26):
  v=(j-8)*.055
  p=np.searchsorted(b.t,v+16.44)
  sm=np.diff(b.p[p-1:p+1],axis=0)[0]/(b.t[p]-b.t[p-1])
  print('%.3f'%v,np.round(b.p[p,::2],2),np.round(sm[::2],2), np.round([finger(b,1)[p,2],toes(b,1)[p,2]],2))
 dump('dive',[(b,dict(name='Spring dive',seed=54))])
