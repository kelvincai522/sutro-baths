from promenade import *
from spec import seat_angle
def audience():
 c=Party('galleries',700);r=c.r
 def watcher(area,q,d,key,level=P,pose='at_rest',turn=0,face=-4,look=-11,**kw):
  x,y,angle=(46.799-q,3.221-d,180) if area else (46.843+d,81.51-q,-90)
  return c.watch(key,x,y,angle+turn,pose,face,look,z=level,depth=1.031 if level==P else .85,title='The promenade • '+pose,**kw)
 def upper(q,d,key,pose,*args,**kw):
  return watcher(0,q,d,key,P,pose,*args,**kw)
 def lower(q,d,key,pose,*args,**kw):
  return watcher(0,q,d,key,D,pose,*args,**kw)
 def opposite(q,d,key,pose,*args,**kw):
  return watcher(1,q,d,key,P,pose,*args,**kw)
 def chairs(side,listed):
  l=[78.3,46.69][side]
  coords=np.linspace(1.6,l-1.6,round((l-3.2)/4.25)+1)
  for i,k1,k2 in listed:
   for j,k in enumerate([k1,k2]):
    if not k:continue
    assert i%4
    q=coords[i]+j*.79;d=[.923,.856][j]
    x,y,angle=(46.799-q,3.221-d,180) if side else (46.843+d,81.51-q,-90)
    a=angle+seat_angle(i,j,side)/deg
    face=r.uniform(-13,11)+(12 if j==0 else -12)*(k1!=None and k2!=None)
    c.perch(k,x,y,a,r.choice(['lap','lap','arms']),face,r.uniform(-12,-5),z=P+.462,kick=False,title='In the cane chairs')
 chairs(0,[(1,'sm07','sf08'),(2,'sf11','sm02'),(3,None,'sf03'),(5,'sm01','sm10'),(7,'sf07','sf10'),(9,'sm03',None),(10,'sf01','sm05'),(11,None,'sm06'),(13,'sf02','sf03'),(15,'sm06',None),(17,None,'sf08'),(18,'sm05','sf09')])
 chairs(1,[(1,'sf08','sm02'),(3,'sm07','sm00'),(6,'sm04','sf07'),(10,'sf00',None)])
 upper(1.018,.538,'sm02','back',23,14)
 upper(1.985,.586,'sf05','lapel',-21,-19)
 upper(3.691,.498,'sm07','rail',0,-12,event=(37.6,39.23,-21))
 upper(4.784,.634,'sf06','speak',-23,-37,gesture=(38.62,40.79),side=-1)
 upper(7.777,.691,'sf01','bow',-21,-33,-1)
 upper(8.65,.645,'sm01','explain',24,-16,-3,gesture=(36.29,37.19),side=1)
 upper(11.895,.493,'sm10','rail',0,-14)
 upper(12.82,.681,'sf11','wave',-8,-11,-5,gesture=(34.891,36.149),side=-1)
 upper(16.301,.69,'sm03','listen',23,24)
 upper(17.228,.81,'sf09','bow',-33,-19,-3)
 upper(19.718,.526,'sm04','hip',-17,-11)
 upper(20.866,.534,'sf02','back',-7,-18,-11)
 upper(25.164,.502,'sm08','rail',0,16)
 upper(25.988,.671,'sm00','speak',-23,-18,-2)
 upper(28.451,.653,'sf05','wave',-18,-22,gesture=(47.11,49.),side=1)
 upper(33.12,.644,'sm06','hip',-16,11)
 upper(36.424,.698,'sf09','speak',21,27,1)
 upper(37.254,.683,'sm05','back',-21,-29)
 upper(41.372,.495,'sm03','rail',0,-23)
 upper(42.261,.568,'sf10','bow',-13,-15)
 upper(49.336,.674,'sm08','explain',24,14)
 upper(50.293,.659,'sm03','back',-27,-12)
 upper(53.317,.564,'sf07','hip',6,-8)
 upper(58.578,.897,'sf00','lapel',-6,-22)
 upper(61.338,.741,'sm11','listen',31,24,-4)
 upper(62.189,.521,'sf04','bow',-21,-23)
 upper(65.336,.623,'sf10','at_rest',13,3)
 upper(66.249,.55,'sm08','point',-8,-14,gesture=(.621,1.84),side=-1)
 upper(70.712,.502,'sm04','rail',0,-24)
 c.walk('sf06',49.53,69.942,0,.932,25.5,53.44,z=P,gaze=-15,endface=-24)
 c.walk('sf08',50.23,69.314,0,.937,25.5,53.4,z=P,gaze=31,endface=-3)
 c.walk('sm05',49.703,32.84,0,1.012,1.,13.15,z=P,gaze=-22,endface=-19)
 opposite(4.021,.51,'sm09','rail',0,-14)
 opposite(4.937,.624,'sf01','lapel',-34,-31)
 opposite(7.865,.637,'sm04','point',-22,-3)
 opposite(9.213,.616,'sf09','bow',-16,-11)
 opposite(11.73,.587,'sm07','back',23,21)
 opposite(17.384,.653,'sm10','at_rest',-16,-2)
 opposite(18.235,.526,'sf02','speak',-27,-18)
 opposite(21.457,.516,'sm01','hip',-8,11)
 opposite(24.328,.634,'sf07','listen',24,19)
 opposite(25.341,.591,'sf08','wave',-27,-31)
 opposite(33.729,.532,'sm11','back',-13,-12)
 # At floor level, some patrons still in day clothes, others in rented bathing suits
 lower(1.94,.889,'bf07','bow',26,11)
 lower(2.822,.844,'bf04','hip',-32,-19)
 lower(6.244,.724,'bm08','signal',-21,-18,guard=True)
 lower(7.69,.93,'bm11','back',16,-11)
 lower(8.957,.861,'bm06','at_rest',-3,-12)
 lower(12.278,.505,'bm10','hip',10,-29)
 lower(13.102,.476,'bm05','rail',0,-7)
 lower(16.691,1.235,'bf03','explain',24,24,-2)
 lower(17.683,1.328,'bf00','lapel',-21,-33,-4)
 lower(20.558,.581,'bm02','back',-5,16)
 lower(21.566,1.248,'bm07','at_rest',-27,-13)
 lower(23.893,.426,'bm11','rail',0,-9)
 lower(27.865,.62,'bf10','wave',-7,-12)
 lower(28.767,.702,'bf07','hip',24,8)
 lower(32.778,.706,'bm09','back',-17,-11)
 lower(33.835,.461,'bm05','rail',0,-2)
 lower(35.474,.93,'bf02','listen',16,13)
 lower(36.467,.831,'bf07','explain',-26,-13)
 lower(40.046,.747,'bm03','back',-29,-16)
 lower(41.778,.43,'bm04','rail',0,-7)
 lower(43.476,.58,'bm08','hip',-12,18)
 lower(45.442,.687,'sm01','back',-9,-14,official=True)
 lower(48.999,.384,'bm01','hips',-19,12)
 lower(50.939,.444,'bf10','rail',0,-9)
 lower(54.763,.928,'bm11','hip',-31,-11)
 lower(55.809,1.317,'bm05','at_rest',-8,-21)
 lower(57.376,.936,'sm06','signal',14,7,official=True)
 lower(60.756,.474,'bf01','rail',0,6)
 lower(61.855,.484,'bf02','hip',-17,-18)
 lower(64.188,.691,'bm10','back',-7,-22)
 lower(69.329,.423,'bm09','rail',0,-16)
 lower(70.315,.394,'bm06','at_rest',-13,-23)
 c.walk('bf05',49.572,38.64,180,.864,7.32,29.217,z=D,gaze=15,endface=31)
 c.walk('bm04',49.439,27.114,0,1.016,1.38,11.282,z=D,gaze=-9,endpose='hip')
 c.walk('bm08',49.594,75.553,0,1.134,34.9,37.88,z=D,gaze=-13)
 for i,(q0,n,gender) in enumerate([(3,2,'f'),(7.02,1,'m'),(11.422,2,'m'),(17.82,3,'m'),(23.21,3,'m'),(27.7,2,'f'),(35.492,2,'f'),(38.53,1,'m'),(43.126,2,'m')]):
  for j in range(n):
   key='b'+gender+('%02d'%r.randrange(12))
   watcher(1,q0+j*.914,r.uniform(.57,.92),key,D,r.choice(['hip','at_rest','speak','back']),r.uniform(-23,21),r.uniform(-14,12))
 c.save()
def seats():
 # Unique small groups on the benches. Each enclosure has its own distribution.
 # Animated collection instances preserve a reasonable per-frame evaluation cost.
 c=Party('tier',940);r=c.r
 count=60
 for i in range(count):
  t=frames(0,60,5);r1=r.uniform
  k='s'+('f' if i%2 else 'm')+('%02d'%((i//2)%12))
  b=Body(k,t)
  ps=r.choice(['lap','lap','arms','edge','lap'])
  ev=r.choice([(16.04,19.02,-18),(29.317,31.893,-21),(45.29,48.776,14),None,None,None,None,None,None])
  c(sit(b,r,(0,0,0),0,ps,(r1(-21,21),r1(-24,-13)),event=ev,manner=r1(.781,1.16)),'Grandstand • '+ps,'seat')
 c.save()
 places=[];recent=[]
 for side,l in enumerate([78.3,46.69]):
  stair=np.linspace(2.11,l-2.11,round((l-4.22)/12.5)+1)
  seats_by_tier=[[] for ri in range(15)]
  # Pairs and groups under the eaves, with a few pockets in the high seats.
  for start,finish in zip(stair,stair[1:]):
   shade=r.uniform(.64,1.28)
   for ri in range(15):
    chance=shade*(.712 if ri<4 else .381 if ri<9 else .153)
    if side==1:chance*=.66
    if r.random()>chance:continue
    num=r.choices([1,2,3,4,5,6,7,8],[2,3,3,4,5,3,1,1])[0]
    pitch=r.uniform(.674,.804)
    q0=r.uniform(start+1.304,finish-1.31-num*pitch)
    runs=[(q0,num)]
    if q0+num*pitch<finish-4.62 and r.random()<.671:runs.append((q0+num*pitch+r.uniform(.52,1.081),r.randint(1,3)))
    if q0>start+4.12 and r.random()<.46:runs.append((start+1.124,3))
    for q0,num in runs:
     for j in range(num):
      q=q0+pitch*j+r.uniform(-.021,.021)
      if q>finish-1.028:continue
      if min([.82]+[abs(q-u) for u in seats_by_tier[ri]])<.618:continue
      seats_by_tier[ri].append(q)
      possible=[v for v in range(count) if v not in recent[-20:]]
      v=r.choice(possible);recent.append(v)
      d=.165+ri*.705+(ri>=6)*1.08+.333+r.uniform(-.029,.041)
      z=7.782+ri*.35+(ri>=6)*.05+.317
      x,y,angle=(46.799-q,3.221-d,180) if side else (46.843+d,81.51-q,-90)
      places.append(dict(index=v,xyz=(x,y,z),a=angle+r.uniform(-11.,12.),s=r.uniform(.941,1.033),side=side,row=ri))
 Path('geometry/perf/seatplan.json').write_text(json.dumps(places))
 print('Placed',len(places),'spectators')
if __name__=='__main__':audience();seats()
