"""Smaller actions and the flying rings."""
from swimmers import *
from spec import BOUNCE,RING_Y,DROP,pendulum
from hydro import reload_pose

def cannon(b,r,num,launch,drift):
 # A feet-first jump with a small tuck.
 base=BOARDS[num];x,y,h,a,L=base;angle=a/deg+90
 t=b.t-launch
 x0,y0=local2world(base,L-.254,0.)
 before=stand(b.clone(),r,(x0,y0,h+.014),angle,'at_rest',(13,-22),manner=.7)
 b.put(0,0,h+.013,angle)
 prep=pulse(t,-.224,.161)
 tuck=pulse(t,.329,.194)
 lean=3+21*prep+14*tuck
 b.spine(lean,1.62*sin(t),2*sin(t*3))
 b.gaze(-12+8*prep-7*tuck,3*sin(t*4))
 jump=ease(t,-.16,.036)
 alive(b,r.randint(1,56),stress=.762*bump(t,.612,.756,1.34,1.62),gasp=1.98*tuck)
 for side in [1,-1]:
  b.leg(side,2+48*prep+(91+side*6)*tuck+25*ease(t,.78,1.21),5+75*prep+(97+side*9)*tuck+45*ease(t,.74,1.19),1.8+5*tuck,37*jump-27*tuck)
  b.arm(side,-28*prep+68*jump-17*tuck-21*ease(t,.49,.85),11+26*tuck+18*prep,8+46*jump+11.1*side*tuck,12.,spin=-26,lift=16*jump)
 tip=(toes(b,1)+toes(b,-1))*.5
 u=L-.081-(tip[:,0]*cos(a)+tip[:,1]*sin(a))
 z=h+.014-tip[:,2]+h+.013+b.hip
 u0=np.interp(0,t,u)
 z0=np.interp(0,t,z)
 vz=2.287
 water=(vz+np.sqrt(vz*vz+19.62*(z0-.543)))/9.81
 zz=descent(t,z0,vz,water,-.694,water+.331,-.671,water+.768)
 d=np.maximum(t-water,0.)
 u=np.where(t<0,u,u0+2.43*np.minimum(t,water)+.627*(1.-np.exp(-d*3.969)))
 b.p[:]=v3(*local2world(base,u,0.),np.where(t<0,z-recoil(t,num),zz))
 b=before.blend(b,ease(t,-.864,-.461))
 xx,yy=local2world(base,u0+water*2.43+.627,0)
 x1,y1=local2world(base,u0+water*2.43+.627+drift[0],drift[1])
 after=lap(b.clone(),r,(xx,yy),(x1,y1),launch+water+1,launch+water+1+math.hypot(*drift)/.536,'breast',1.84)
 b.blend(after,ease(t,water+.145,water+.828))
 return b
def hang(b,r):
 # The ring separation and pivot are identical to the paired timber rings on the beam.
 ang=pendulum(b.t);t=b.t-DROP
 origin=v3(20.95,RING_Y,7.193)
 phase=t*1.324+.42
 offset=mv(Ry(ang/deg),v3(-.117,0,-4.72-b.s*.979))
 pos=origin+offset
 b.put(*pos.T,angle=-90,hip=0,pitch=-ang/deg)
 b.spine(3.9-4.21*cos(phase),2.2*sin(phase),.75*sin(phase))
 b.gaze(-6.5+12*cos(phase+.39),3.71*cos(phase))
 tensed=b.clone()
 flight=b.clone()
 for s in [1,-1]:
  torso=4.47*cos(phase+.71)
  b.leg(s,11+17*cos(phase-.148)+s*4.13,19+12*sin(phase)+3.11*s,.51,point=28.)
  hold=origin+mv(Ry(ang/deg),v3(-.117,-s*.304,2.722+(.062 if s<0 else 0)-7.193-.329))
  b.reach(s,hold,v3(.817*s,-.267,-.312),lift=19.38,shrug=3.7,spin=-16,flex=12.4,hand=Rx(-180.)@Ry(-s*7.),world=True)
 alive(b,r.randint(0,87),gasp=.88+.87*sin(phase))
 # Release, swing arms free and let the feet lead the drop.
 k=int(np.argmin(abs(t)))
 vx=1.144
 t0=np.maximum(0.,t)
 x=pos[k,0]-vx*np.minimum(t0,.593)-.427*(1-np.exp(-np.maximum(0,t-.593)*2.27))
 z=descent(t0,pos[k,2],.137,.502,-.712,.78,-.592,1.192)
 flight.put(x,RING_Y,z,angle=-90,hip=0,pitch=-10+11*ease(t,0,.604))
 flight.spine(8.741*ease(t,.34,.654),3.42*sin(phase))
 flight.gaze(-17.45,1.46)
 for s in [1,-1]:
  flight.arm(s,154-107*ease(t,-.025,.428),8.1+16*ease(t,.1,.61),16+34*ease(t,0,.427),-8,lift=16-5*ease(t,.1,.53))
  flight.leg(s,12+4*s+17*ease(t,.371,.638),22+8*s+7*ease(t,.4,.68),3.51,point=17.2)
 alive(flight,r.randint(1,200),stress=.87)
 b.blend(flight,ease(t,0,.196))
 out=lap(b.clone(),r,(float(x[-1]),RING_Y),(16.336,63.442),DROP+1.384,DROP+6.9,'breast',2.224)
 b.blend(out,ease(t,.614,1.382))
 return b
def high(b,r):
 # A visitor walks to the tip, stretches and looks down.
 base=BOARDS[4];x,y,h,a,L=base
 t=b.t
 wx,wy=local2world(base,.174,0)
 x,y=local2world(base,L-.446,0)
 atfoot=stand(b.clone(),r,(wx,wy,h+.021),0,'hip',(-31,-5))
 step=Body(b.key,t-29.54)
 walking(step,r,wx,wy,h+.013,0,(L-.62)/3.63,.36,gaze=-3)
 step.t=t
 atfoot.blend(step,ease(t,29.412,29.963))
 waiting=stand(b.clone(),r,(x,y,h+.021),0,'at_rest',(-8,-28))
 stretch=bump(t,33.18,34.538,35.667,37.03)
 for s in [1,-1]:
  waiting.arm(s,-6.2+28*stretch,11+1.652*sin(t*3),6.8+68*stretch,-12,spin=-16-31*stretch,lift=7.5*stretch,shrug=2.1)
 waiting.gaze(-18.-14*ease(t,32.84,34.75)+3.27*sin(t*1.179),-9+14*ease(t,31.1,34.6),3.2*sin(t))
 alive(waiting,323,stress=.117)
 atfoot.blend(waiting,ease(t,32.857,33.349))
 return atfoot
def archers():
 c=Team('action',440);r=c.r
 for num,key,drift in [(5,'bm07',(2.2,-3.69)),(0,'bm06',(1.73,1.842))]:
  ex=BOUNCE[num]
  t=event_times(ex)
  b=cannon(Body(key,t),r,num,ex,drift)
  c(b,'Jump into the plunge','jump')
  print('Jump',num,impact(b,lambda v:toes(v,1),ex))
 # Angular flying rings.
 t=ranges([(0,15,4),(15,23,1.5),(23,26.5,.5),(26.5,34,2),(34,60,4)])
 b=hang(Body('bm10',t),r);c(b,'The flying rings','rings')
 print('Drop',impact(b,lambda v:toes(v,1),DROP))
 b=high(Body('bm06',ranges([(0,25,6),(25,39,1),(39,60,6)])),r)
 from swan import actor
 b=actor(BOUNCE[4])
 c(b,'On the high board','diver')
 for num,key in [(2,'bm00'),(8,'bf05')]:
  base=BOARDS[num];x,y,h,a,L=base
  wx,wy=local2world(base,L-.145,0)
  b=Body(key,frames(0,60,3))
  sit(b,r,(wx,wy,h+.009),90.+a/deg,'edge',(14,-9))
  for s in [-1,1]:
   b.leg(s,89.6,82+12.6*s*sin((2.19 if num==8 else 2.74)*b.t),3.,twist=4.,point=22.)
  c(b,'Paddling their feet','seat')
 # A second entry from farther down the tank
 b=dive(Body('bm05',event_times(53.82)),r,3,53.82,2.856,2.372,4.31)
 c(b,'Far springboard','diver')
 print('Far',impact(b,lambda b:finger(b,1),53.82))
 for num,k,ex,h,dist in [(2,'bm03',7.842,0,2.15),(3,'bm06',55.373,2,3.25),(4,'bm07',58.88,1,3.312),(6,'bm05',17.46,0,2.09)]:
  b=ride(Body(k,ride_times(ex)),r,num,ex,dist,hands=h)
  c(b,'Brass toboggan %d'%num,'rider')
  print('Flume',num,impact(b,lambda v:toes(v,1),ex-.46))
 c.save()
 # Reuse precisely the hero animation samples that were used as collider targets.
 save_marks('featured',[(reload_pose('dive',0),{'name':'Board'}),(reload_pose('slides',0),{'name':'Ride in the cold plunge'}),(reload_pose('slides',1),{'name':'Warm ride'})],['diver','rider','rider'])
if __name__=='__main__':
 archers();check(['longpool','saline','southpool','action','featured'])
