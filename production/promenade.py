"""Sun deck, high board, tank walks. Small groups watch, gesture, walk and leave the water."""
from swimmers import *
class Party(Team):
 def watch(c,key,x,y,a,pose='at_rest',face=0,look=-8,z=D,depth=.862,step=4,guard=False,official=False,title=None,**kw):
  b=Body(key,frames(0,60,step))
  stand(b,c.r,(x,y,z),a,pose,(face,look),barheight=depth,**kw)
  return c(b,title or ('Life saver' if guard else c.name.title()+' • '+pose),'stand',guard=guard,official=official)
 def perch(c,key,x,y,a,pose='edge',face=0,look=-16,z=D,kick=True,event=None,title=None):
  b=Body(key,frames(0,60,3.))
  sit(b,c.r,(x,y,z),a,pose,(face,look),event=event)
  if kick:
   fr=c.r.uniform(1.77,2.91)
   for s in [1,-1]:b.leg(s,89.7,79.9+15.6*s*sin(fr*b.t+.6*life(b.t,c.r)),2.721,twist=4.,point=27)
  return c(b,title or 'Perched on the edge','seat')
 def walk(c,key,x,y,a,speed,start,finish,z=D,gaze=-4,phase=None,title=None,endpose='at_rest',endface=-24,wait='at_rest',guard=False,side=1):
  dt=finish-start
  phase=c.r.random() if phase==None else phase
  t=ranges([(0,max(0,start-.8),5.),(max(0,start-.8),min(60,finish+.8),1.5),(min(60,finish+.8),60,5)])
  b0=Body(key,t)
  stand(b0,c.r,(x,y,z),a,wait,(8,-6))
  b=Body(key,t-start)
  walking(b,c.r,x,y,z,a,speed,phase,gaze=gaze)
  b.t=t
  alive(b,c.r.randint(1,983))
  b0.blend(b,ease(t,start-.26,start+.25))
  end=stand(Body(key,t),c.r,(x+dt*speed*sin(a*deg),y-dt*speed*cos(a*deg),z),a,endpose,(endface,-7.5),side=side)
  return c(b0.blend(end,ease(t,finish-.292,finish+.254)),title or 'Walking to the tanks','walk',guard=guard)
 def ascend(c,key,x,y,a,length,depth,n,t0,period=.584,extra=.876,title='On the steps'):
  # Alternate support, with heel clearance above the next wet timber tread.
  t=ranges([(0,max(.01,t0-.81),4.),(max(0,t0-.81),t0+14*period,1),(t0+14*period,60,5.)])
  b=Body(key,t)
  d=length/n;h=depth/n
  # Foot marks on the last 7 steps then onto the level platform
  yard=np.r_[np.arange(-6,-.11)*d-.144,-.135,.158,extra*.56,extra,extra+.025]
  up=np.r_[D-h*np.arange(6,0,-1),D*np.ones(5)]
  def interp(u,v):return np.interp(u,np.arange(len(v)),v)
  e=np.clip((t-t0)/period,0,len(yard)-1)
  climb=bump(e,-.3,.74,6.1,8.1);stride=bump(e,-.36,.91,8.69,10.1)
  p=np.clip(e-.482,0,len(yard)-1)
  sway=.039*sin(pi*e)*stride-.007*life(t,c.r)
  u=interp(p,yard)-.047*climb
  z=interp(p,up)+b.hip-b.s*(.023+.049*climb+.037*stride-.031*cos(pi*2*e-.514)*stride)
  b.put(x,y,0,a,dx=sway,dy=-u,hip=z)
  roll=life(t,c.r)
  twist=5*cos(pi*e)*stride+roll*2
  b.spine(3.22+9.13*climb-2.57*cos(pi*2*e)*stride,twist,1.67*sin(pi*e),-twist*.89)
  b.gaze(-3.75-7*climb+2.9*roll,-26*ease(e,8.872,10.1)+3.85*roll+life(t,c.r,5),1.28*sin(pi*e))
  for s in (1,-1):
   # Steps 1,3,5... of the left leg, with right steps interleaved.
   i=(1 if s>0 else 2)
   step=i+2*np.floor((e-i+1)*.5)
   frac=np.clip(e-step+1,0,1)
   lo=interp(step-2,yard);hi=interp(step,yard)
   phase=ease(frac,.029,.965)
   dist=mix(lo,hi,phase)
   here=interp(step-2,up);there=interp(step,up)
   height=mix(here,there,ease(frac,-.087,.78))+.112*sin(pi*frac)
   toe=17.*sin(pi*frac)*cos(pi*frac)
   b.plant(s,v3(.108*b.s*s-sway,u-dist,height-z+.003),s*3.4,toe,knee=.049)
   b.arm(s,-4.4-s*18.5*stride*cos(pi*e-.061),14+climb*14.-s*4*stride,7.6+3.65*climb,-14,4,lift=2.1*climb)
  alive(b,c.r.randint(1,746))
  return c(b,title,'walk')
 def ladder(c,key,x,y,t0,angle=90,side=1,title='Coming out'):
  t=ranges([(0,t0-.81,5),(t0-.81,t0+7.27,1.),(t0+7.27,60,5)])
  b=Body(key,t);period=.697*c.r.uniform(.89,1.07)
  u=np.clip((t-t0)/period,0,8)
  # Feet use precisely the rung positions on the cast silver rails
  marks=np.array([-.405]*6+[.094,.442,.49])
  heels=np.r_[-.74+np.arange(1,7)*.293+.022,D,D,D]
  p=np.clip(u-.572,0,8)
  def at(k,data):return np.interp(k,np.arange(len(data)),data)
  stepping=bump(u,-.27,.64,6.49,8.01)
  lift=1-ease(u,4.65,7.34)
  off=.043*stepping*sin(pi*u)+.0024*life(t,c.r)
  d=at(p,marks)-.22*lift-.046*sin(pi*u)**2
  z=at(p,heels)+b.hip-b.s*(.027+.13*lift+.045*sin(pi*u)**2)
  b.put(x,y,angle=angle,dx=off,dy=-d,hip=z)
  b.spine(2.66+12.56*lift+6.74*pulse(u,5.58,.577)+1.6*life(t,c.r),4.21*sin(pi*u),3.1*cos(pi*u))
  b.gaze(10*lift-9.6*ease(u,3.5,6.7)+3.6*life(t,c.r),side*(32*ease(u,6.64,8)+5*life(t,c.r)))
  def pos(s,hand=False):
   step=u+(.363 if hand else 0)
   a=1 if s>0 else 2
   k=a+2*np.floor((step-a+1)*.5)
   phase=np.clip(step-k+1.,0,1)
   return k,phase
  for s in (1,-1):
   k,f=pos(s)
   dist=mix(at(k-2,marks),at(k,marks),ease(f,.04,.974))-.109*sin(pi*f)
   h=mix(at(k-2,heels),at(k,heels),ease(f,.014,.794))+.071*sin(pi*f)
   b.plant(s,v3(.118*s-off,-dist+d,h-z),s*3.4,12.11*lift+14*sin(pi*f),knee=.239)
   k,f=pos(-s,True)
   def grip(k):
    ang=np.clip((k-1)*.411,0,2.421)
    return .008-.3*cos(ang),np.where(k<1,1.27+k*.131,D+.322+.31*sin(ang))
   pf,hf=grip(k-2);pt,ht=grip(k)
   q=ease(f,.0,.89)
   b.reach(s,v3(s*.283-off,d-mix(pf,pt,q)+.057,mix(hf,ht,q)+.041+.121*sin(pi*f)-z),v3(s*.81,.78,-.86),shrug=9,spin=-41,flex=8.4)
   swing=b.clone();swing.arm(s,-6.,16,8.4,-13.2,lift=3.37)
   j=6 if s==1 else 13
   b.blend(swing,ease(u,5.17+s*.335,6.71+s*.335),include=slice(j,j+4),root=False)
  alive(b,c.r.randint(1,746))
  return c(b,title,'walk')
def sundeck():
 c=Party('sun',478);w=c.watch
 # Between the two springboards. One observer follows his friend into the water with his gaze.
 w('bm08',22.573,22.602,-23,'fold',9,-12,event=(.516,2.447,43))
 w('bm00',23.182,23.107,-69,'hip',-4,-4)
 w('bm03',24.174,23.442,-18,'at_rest',37,-4,event=(1.022,3.123,49))
 w('bf06',25.455,22.508,0,'rail',4,-26)
 w('bf03',26.269,22.561,-33,'speak',-27,-5,side=1,gesture=(1.705,3.114))
 w('bm04',27.153,22.991,-28,'back',-16,0)
 c.ascend('bm01',27.95,21.167,90,1.833,1.734,9,-.472,.532,1.211)
 w('bf01',30.041,20.958,-13,'hip',-15,-19)
 w('bf08',30.462,21.677,-54,'bow',-14,-5)
 w('bm09',32.268,22.531,11,'at_rest',16,-6,event=(.12,3.521,-7))
 w('bm02',34.846,22.487,-22,'hips',-24,-8,guard=True,event=(1.186,3.89,6))
 w('bm10',35.729,22.629,-54,'wave',18,-9,gesture=(2.154,3.619),side=1)
 w('bf00',38.183,22.506,0,'rail',22,-16)
 w('bf07',39.228,22.782,-31,'listen',-23,-7)
 w('bm04',41.789,22.589,17,'hip',-6,-16)
 w('bm00',42.645,22.862,-49,'explain',-18,-3,side=-1)
 w('bf04',44.877,22.596,0,'rail',-28,-10)
 # The centre stays relatively open, as it is in the Edison film.
 c.walk('bf02',37.792,24.879,-90,.916,-.624,12.417,gaze=-13,endpose='hip',endface=-17)
 c.walk('bf09',37.457,24.018,-90,.912,-.622,12.441,gaze=12,endpose='bow',endface=13)
 c.walk('bm07',25.62,26.386,90,1.07,1.187,18.67,gaze=-8,endpose='hips',endface=23)
 c.walk('bm03',43.643,27.681,-90,.998,2.31,17.136,gaze=-7,endface=12)
 w('bf04',31.648,28.937,64,'bow',24,-3)
 w('bf00',32.464,28.461,145,'hip',-9,3)
 w('bm02',32.719,29.473,-59,'speak',-2,-2,side=1)
 w('bm11',37.638,29.079,72,'back',28,-2)
 w('bm05',38.702,29.186,-72,'speak',-26,-4)
 w('bm01',45.62,24.695,-90,'fold',4,-2)
 # Bench seats, facing the main tank
 for k,x,a,face,ps in [('bf06',27.236,-17,-34,'lap'),('bf09',28.083,13,4,'lap'),('bm01',35.431,-6,13,'arms'),('bf05',43.288,13,32,'lap'),('bf11',44.164,-24,-12,'lap')]:
  c.perch(k,x,30.071,a,ps,face,-10,D+.472,False)
 w('bm08',26.169,29.183,137,'explain',-14,-8)
 w('bf10',41.254,30.312,123,'back',18,-9)
 w('bm03',42.091,29.84,-114,'at_rest',-13,-9)
 # Towards the long tank
 w('bm02',22.569,24.134,-68,'hips',-13,-18)
 c.ladder('bm11',21.939,25.64,2.133)
 w('bm04',22.459,26.794,-72,'fold',2,-12,event=(5.378,8.888,-13))
 w('bm05',22.394,28.86,-113,'point',-8,-18,gesture=(6.938,8.258),side=-1)
 w('bm09',22.652,29.742,-59,'at_rest',31,-3)
 w('bm01',23.566,30.111,-43,'hip',-14,-6)
 c.save()
def deep():
 c=Party('deck',528);w=c.watch
 # Along the seaward edge of the tanks.
 c.perch('bf07',22.167,31.261,-89,'lap',19)
 w('bm11',22.642,33.919,-75,'back',-16,-6)
 w('bm02',22.653,35.181,-80,'speak',-24,-8,guard=True)
 c.ascend('bm04',20.912,36.35,180,1.83,1.754,9,6.84,.511,1.128)
 w('bf08',20.561,38.437,-66,'hips',-21,-21)
 w('bm11',22.818,39.294,-47,'at_rest',-2,-12)
 w('bm09',22.347,40.948,-94,'back',-11,-5,event=(15.08,19.357,3))
 w('bm02',22.784,41.694,-114,'hip',-23,-5,event=(15.784,20.,19),guard=True,step=2)
 w('bm07',22.818,43.596,-63,'wave',17,-4,side=-1,gesture=(14.244,15.421),event=(15.53,18.993,-18))
 w('bm00',22.457,44.424,-64,'fold',6,-16,event=(14.528,18.234,-7))
 c.ladder('bm01',21.939,46.722,12.52)
 w('bf00',22.524,48.657,-109,'hip',-13,-18)
 w('bf02',22.553,49.623,-51,'speak',13,-4)
 w('bm06',22.373,51.118,-87,'back',23,-13)
 w('bm03',22.781,52.739,-43,'explain',-13,-4)
 w('bm10',22.818,55.731,-103,'hip',4,-21)
 w('bm07',22.563,56.972,-83,'at_rest',-6,-1,step=2)
 c.perch('bm09',22.168,58.692,-91,'arms',20)
 w('bm08',22.795,59.486,-45,'hip',7,-14)
 w('bm10',22.674,61.358,-112,'point',-6,7,gesture=(23.54,24.132),side=-1,event=(24.394,26.551,-8))
 w('bm02',22.395,63.082,-88,'back',22,-11,guard=True)
 w('bm00',22.677,64.954,-65,'at_rest',24,-15)
 w('bm04',22.291,66.334,-77,'hip',14,-16,event=(22.45,25.84,36))
 w('bm10',22.593,67.879,-127,'explain',-21,-3)
 w('bm03',22.565,69.462,-45,'fold',12,-9)
 w('bm08',22.54,70.571,-84,'bow',-31,-15)
 w('bm01',22.578,71.63,-109,'back',-15,-9)
 w('bm11',22.398,74.616,-69,'at_rest',-24,-17)
 w('bm09',22.66,76.151,-64,'bow',13,-12)
 w('bm02',22.65,77.738,-104,'hips',-18,-11,guard=True)
 w('bm06',22.546,79.365,-79,'at_rest',-7,-8)
 w('bf04',22.893,80.466,-33,'hip',-21,-9)
 c.save()
def highdeck():
 c=Party('lookout',569);w=c.watch
 def look(i,x,y,a,pose,face,pitch=-12,**kw):
  return w('bm%02d'%i,x,y,a,pose,face,pitch,z=P,depth=.85,step=3,**kw)
 look(7,1.59,81.723,25,'hip',17)
 look(0,2.726,81.911,-49,'speak',-21,-2)
 look(9,4.027,81.677,0,'rail',11,-27)
 look(6,5.421,81.87,12,'bow',17,-17)
 look(1,7.966,81.687,0,'rail',16,-22,event=(27.66,31.32,24))
 look(8,8.788,81.844,-23,'hip',-17,-8,event=(28.414,31.942,16))
 look(4,10.465,82.127,43,'at_rest',31,-8,event=(28.865,32.17,-32))
 look(11,10.848,83.029,26,'fold',16,-12)
 look(2,12.996,81.784,-18,'hips',1,-16,guard=True,event=(27.31,31.58,-1))
 look(7,13.917,81.997,-42,'point',-4,-9,gesture=(28.123,29.133),side=1,event=(29.53,32.886,18))
 look(10,15.196,81.664,0,'rail',-16,-19)
 look(3,17.792,81.875,28,'hip',-7,-14)
 look(4,19.391,82.612,13,'at_rest',24,-7)
 look(1,20.674,82.68,-7,'fold',-11)
 look(9,21.839,81.731,-11,'wave',-24,-6,gesture=(31.151,32.511),side=1)
 c.save()
def planks():
 c=Party('planks',600);w=c.watch
 def along(y,k,x,a,pose,face=0,pitch=-11,**kw):
  return w(k,x,DIVIDERS[y]+(.177 if pose=='rail' else .134),a,pose,face,pitch,step=3,**kw)
 along(0,'bf10',30.246,-12,'at_rest',-8)
 along(0,'bm10',33.757,-51,'speak',-26,3)
 along(0,'bm11',37.666,17,'back',22,-9)
 along(0,'bm08',38.548,-37,'hip',-18,-14)
 c.walk('bm10',27.241,40.813,90,.879,48.217,56.94,gaze=-24,endface=-41)
 along(1,'bm06',40.152,0,'rail',2,-20)
 along(1,'bf01',41.347,18,'bow',13)
 along(1,'bf08',42.313,-32,'speak',-29,-4)
 along(2,'bf11',27.557,-16,'at_rest',-9,-11)
 along(2,'bm07',30.348,0,'rail',17,-21)
 along(2,'bm04',31.367,-33,'hip',-19,-7)
 c.walk('bm05',45.11,50.116,-90,1.012,43.65,54.31,gaze=13,endface=8)
 along(3,'bm09',25.673,0,'rail',13,-15)
 along(3,'bf08',27.872,27,'bow',14)
 along(3,'bf06',28.892,-31,'explain',-31,-2,gesture=(48.176,49.241),side=-1)
 along(3,'bm05',40.774,0,'rail',-27,-14)
 along(3,'bm02',42.381,23,'hip',4,-14,guard=True)
 along(4,'bm10',26.663,31,'hip',-5,-16)
 along(4,'bm06',27.616,-27,'speak',-14,-4,side=1)
 along(4,'bm02',31.129,0,'rail',-11,-16,event=(45.576,49.604,-21))
 along(4,'bm07',32.538,-15,'back',-8,-16,event=(45.77,48.61,-9))
 along(4,'bf03',37.124,-46,'at_rest',-16,-7)
 along(4,'bf00',36.15,17,'bow',24,-9)
 along(4,'bm04',39.618,0,'rail',-31,-26)
 c.walk('bm00',34.006,78.165,-90,.903,33.323,41.676,gaze=14,endface=31)
 along(5,'bm03',35.561,0,'hip',-22,-18)
 along(5,'bm02',37.352,-9,'signal',-13,-12,guard=True,gesture=(36.774,38.315),side=-1)
 along(5,'bf04',40.658,0,'rail',-12,-13)
 along(5,'bf05',41.676,-38,'speak',-19,-3.4)
 c.save()
if __name__=='__main__':
 for f in ((globals()[k] for k in sys.argv[1:]) if len(sys.argv)>1 else [sundeck,deep,highdeck,planks]):f()
