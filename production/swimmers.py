"""On the pool floor and in lanes of the big L, bathers moving independently of the lens."""
from company import Company
from chutes import *
from pathlib import Path
from scipy.spatial.distance import cdist
class Team(Company):
 def __init__(self,name,seed):
  super().__init__(name,seed)
  self.marks=[]
 def __call__(self,b,role='',pace='other',**opts):
  self.marks.append(pace)
  return super().__call__(b,role,**opts)
 def tip(self,key,start,end,t0,t1,stroke='breast',rate=1.94,step=2,face=0):
  s=max(0.,t0-1.13);q=min(60,t1+1.13)
  tt=ranges([(0,s,4),(s,q,step),(q,60,4)])
  b=Body(key,tt)
  return self(lap(b,self.r,start,end,t0,t1,stroke,rate,face),stroke,stroke)
 def float(self,key,x,y,a,gaze=0,dep=.073,step=4,who='Treading water'):
  b=Body(key,frames(0,60,step))
  return self(tread(b,self.r,x,y,a,gaze,dep),who,'tread')
 def feet(self,key,x,y,a,bed,pose='bow',face=(0,-6),**kw):
  b=Body(key,frames(0,60,5))
  stand(b,self.r,(x,y,-bed),a,pose,face,**kw)
  return self(b,'Along the shallows','wade')
 def save(self):
  super().save()
  # Sample water contact positions, and retain the points for clearance checks.
  save_marks(self.name,self.cast,self.marks)
def save_marks(name,items,actions):
 data=[];ts=np.arange(0,1441)/24
 for (b,kw),label in zip(items,actions):
  def part(n,s=1):return b.point(n,b.B[n]*s)
  pts=[b.p,b.point(3,(0,-.066,.089)),mouth(b),b.point(7),b.point(14),b.point(8),b.point(15),part(9,.99),part(16,.99),b.point(11),b.point(18),part(12,1.02),part(19,1.02)]
  data.append(CubicSpline(b.t,np.stack(pts,axis=1))(ts).astype('f'))
 np.savez('geometry/perf/'+name+'_touch.npz',p=data,types=actions,names=[m.get('name',name) for b,m in items])
def northwater():
 c=Team('longpool',221)
 # Deep end. The west wall lanes counter the camera's approach.
 c.tip('bm06',(2.21,14.36),(2.21,74.872),-.55,55.23,'overarm',1.64)
 c.tip('bm05',(4.38,65.29),(4.32,8.78),.25,56.69,'breast',1.91)
 c.tip('bf04',(6.367,17.481),(5.93,64.213),.23,56.67,'slow',2.32)
 c.tip('bm07',(7.892,69.52),(7.93,17.72),1.5,55.22,'overarm',1.72)
 c.float('bm09',4.76,81.927,3)
 c.float('bm08',7.421,79.483,-41)
 c.float('bf05',6.124,78.978,86.3)
 c.float('bm03',8.964,75.09,-64,-7,step=2)
 c.float('bm07',7.313,74.372,131,step=2)
 c.float('bm04',3.722,72.31,162)
 c.float('bm01',17.631,77.246,165.1)
 c.float('bm00',18.541,80.687,-63.1)
 c.float('bm02',14.342,74.194,-64,12,step=2)
 c.float('bm06',15.531,73.411,120.,13,step=2)
 c.float('bm05',16.98,69.385,-54,-5,step=2)
 c.float('bf06',4.585,69.676,15)
 c.float('bm09',13.872,65.748,142,step=2)
 # Steady paired lengths below the hanging apparatus
 c.float('bm08',16.781,61.869,33,step=2)
 c.float('bm03',17.726,60.327,-156,step=2)
 c.tip('bm00',(11.832,48.58),(12.26,66.77),2.84,26.216,'slow',2.059,2,face=-12)
 c.tip('bm05',(19.578,58.471),(10.771,52.473),14.301,25.275,'overarm',1.563,1,face=21)
 c.float('bm01',19.507,52.53,-46,-12,step=2)
 c.float('bm04',18.38,51.674,122,17,step=2)
 c.float('bf01',15.829,48.687,-62,step=2)
 c.float('bm09',14.221,48.137,89,-9,step=2)
 c.float('bm06',18.88,46.178,-56,14,step=2)
 c.float('bm07',21.19,45.703,-100)
 c.float('bm02',19.801,38.918,-83,-6,step=2)
 c.float('bm01',18.521,38.371,92,20,step=2)
 c.tip('bm04',(9.621,32.968),(10.36,14.196),-.42,21.24,'breast',2.064,2,face=-27)
 c.tip('bm03',(12.968,19.63),(13.516,38.628),.262,20.27,'overarm',1.76,2,face=35)
 c.float('bm00',11.421,36.687,8)
 c.float('bm11',10.486,35.578,139)
 c.float('bf09',20.934,33.883,-50)
 c.float('bm01',18.877,32.48,98)
 c.float('bm03',16.48,32.646,-67)
 c.float('bm06',20.434,24.919,-29)
 c.float('bf05',18.912,23.894,103)
 c.float('bm01',15.592,22.125,-162)
 c.float('bm08',16.32,23.569,-29)
 c.float('bm05',11.969,25.374,-142)
 c.save()
def southwater():
 c=Team('southpool',283)
 c.tip('bm00',(3.511,5.593),(42.118,5.67),-.8,36.1,'overarm',1.724)
 c.tip('bf08',(42.394,7.893),(5.68,8.039),2.384,45.1,'slow',2.254)
 c.tip('bm04',(2.892,10.19),(43.233,9.804),7.372,44.24,'breast',1.948)
 c.tip('bf06',(17.772,12.902),(34.479,12.228),-.1,23.31,'slow',2.23)
 c.tip('bm02',(35.66,15.84),(13.451,15.891),5.13,26.24,'overarm',1.614)
 c.float('bf11',43.527,18.297,-121,2)
 c.float('bm05',42.312,19.41,111)
 c.float('bm00',40.366,20.742,-41)
 c.float('bm04',38.142,19.731,56)
 c.float('bm03',37.729,17.987,152)
 c.float('bm09',38.946,16.779,-161)
 c.float('bm11',36.735,12.123,-82)
 c.float('bf10',40.777,11.471,34)
 c.float('bm09',32.708,20.445,-63)
 c.float('bf01',30.476,19.154,-145)
 c.float('bf11',29.108,18.727,132)
 c.float('bm06',26.89,18.102,160)
 c.float('bm05',27.441,19.71,7)
 c.float('bm00',23.097,17.233,121)
 c.float('bm08',20.911,18.333,46)
 c.float('bf00',19.62,19.769,46)
 c.float('bm11',12.38,11.876,-19)
 c.float('bm01',9.26,12.15,-19)
 c.float('bm00',7.912,14.933,101)
 c.float('bm06',5.85,14.922,101)
 c.save()
def warmwater():
 c=Team('saline',320)
 # The five rectangular heated saltwater baths get independent swimmers.
 c.tip('bf00',(26.657,32.786),(38.231,32.869),1.42,18.564,'slow',2.513)
 c.feet('bf05',36.964,35.439,-58,1.232,'speak',(3,-6))
 c.feet('bf06',35.217,34.798,143,1.232,'bow')
 c.feet('bm06',45.742,36.924,-63,1.232,'hip')
 c.feet('bm02',44.262,35.551,134,1.232,'speak')
 c.feet('bm11',42.639,38.126,45,1.232,'at_rest')
 c.tip('bm09',(41.14,39.004),(26.75,38.81),38.59,54.33,'overarm',1.565)
 c.float('bm08',27.87,34.619,158)
 c.tip('bm03',(26.381,42.269),(44.267,42.123),36.12,55.779,'breast',1.844)
 c.float('bf07',38.171,45.236,97,step=2)
 c.float('bf02',39.673,45.672,-64,step=2)
 c.float('bm05',41.184,47.303,-131)
 c.float('bm07',42.252,46.386,127)
 c.float('bm01',45.384,48.691,-45)
 c.tip('bm00',(38.98,48.497),(26.875,48.278),3.26,18.49,'slow',2.113)
 c.float('bm09',27.812,43.769,69,step=2)
 c.tip('bm03',(43.887,51.692),(27.427,51.733),35.933,55.43,'overarm',1.699,1)
 c.float('bf06',37.719,55.097,44,4)
 c.float('bm01',39.083,54.354,-71)
 c.float('bm05',42.664,55.416,-62)
 c.tip('bm08',(26.712,57.692),(44.81,57.568),.83,23.37,'breast',2.135)
 c.float('bm11',26.417,52.982,96,step=2)
 c.float('bm00',27.826,53.34,-62,step=2)
 c.tip('bf08',(44.751,60.902),(27.159,60.987),32.691,57.19,'slow',2.401,1)
 c.float('bm06',28.66,66.507,96,-19,step=2)
 c.float('bm08',26.756,66.09,62,step=2)
 c.float('bm11',40.71,66.759,15)
 c.float('bf05',41.393,65.35,-153)
 c.float('bf03',43.719,63.66,93)
 c.float('bm01',45.037,63.624,-90)
 c.float('bm08',42.441,62.673,-53)
 c.tip('bm05',(27.401,70.488),(41.332,70.563),30.194,45.855,'breast',1.89,1)
 c.feet('bf05',31.45,74.368,63,1.232,'at_rest')
 c.feet('bf11',32.736,75.263,-87,1.232,'hip')
 c.float('bf01',27.46,75.376,44,step=3)
 c.float('bm06',29.67,76.723,31,step=3)
 c.feet('bm07',43.063,73.343,-73,1.232,'at_rest')
 c.feet('bm11',41.845,72.986,103,1.232,'speak')
 c.float('bm09',38.143,75.711,-47)
 c.float('bm03',36.554,76.325,61)
 # Separate fresh-water plunge below the Ladies' gallery.
 for key,x,y,a,p in [('bf11',26.27,80.13,52,'hip'),('bf09',27.386,79.688,-39,'bow'),('bf01',33.684,79.946,58,'speak'),('bf06',34.883,80.279,-51,'listen'),('bf02',40.623,79.436,166,'hip'),('bf07',43.546,79.668,-73,'at_rest')]:
  c.feet(key,x,y,a,.979,p)
 c.save()
def check(teams):
 d=[np.load('geometry/perf/'+k+'_touch.npz',allow_pickle=False) for k in teams]
 pts=np.concatenate([a['p'] for a in d])
 kinds=np.concatenate([a['types'] for a in d])
 names=np.concatenate([a['names'] for a in d])
 points=pts[:,::4,1]
 report=[]
 # Check all mutual chest-chest and head clearances. Camera against the closest upper body.
 for i,p in enumerate(points):
  if i+1==len(points):break
  t1=p[None]-points[i+1:]
  md=np.linalg.norm(t1,axis=-1)
  for k in np.where(md.min(axis=1)<.767)[0]:
   report.append((md[k].min(),names[i],names[i+k+1],(md[k].argmin()/6.)))
 print(len(report),'nearby pairs /',len(pts),'bathers')
 for d,a,c,t in sorted(report)[:20]:print('%5.2f m'%d,a,c,'%.2f s'%t)
 cam=np.load('geometry/route.npy')
 gap=np.linalg.norm(pts[:,::4,:9]-cam[None,::4,None,:3],axis=3).min(axis=2)
 for k in np.where(gap.min(axis=1)<1.675)[0]:print('lens',names[k],round(gap[k].min(),3),'%.2fs'%(gap[k].argmin()/6.))
if __name__=='__main__':
 targets=sys.argv[1:] or ['long','south','warm','review']
 if 'long' in targets:northwater()
 if 'south' in targets:southwater()
 if 'warm' in targets:warmwater()
 if 'review' in targets:check(['longpool','saline','southpool'])
