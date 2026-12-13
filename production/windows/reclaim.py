"""Settle the ends of scanned faces into the underlying outcrop."""
from projected import *
def gentle():
 d=dict(np.load(P/'walls.npz'))
 patch=[]
 for k,offset,ratio in [
  (0,(0.,.0,.15),(1.,1.03,1.01)),
  (1,(.1,0.,-.67),(1.,1.,.91)),
  (2,(.2,1.163,.01),(.744,1.03,.879)),
  (3,(1.1,1.71,-1.873),(.931,.916,.755)),
  (4,(-1.717,-3.01,.316),(1.18,1.024,1.012)),
  (5,(1.71,-.115,.348),(.847,1.,.891)),
  (6,(.148,-.485,.07),(.981,1.1,1.023)),
  (8,(.544,.3,-.441),(.934,1.,.877)),
  (9,(1.046,1.418,.274),(1.,.93,1.063)),
  (10,(.93,.481,-.761),(.935,.944,.983)),
  (12,(1.71,.148,-.541),(.771,.988,.967)),
  (18,(.12,-.46,.117),(.94,1.311,.862)),
  (19,(-.45,.437,-.244),(.98,1.,1.01)),
  (20,(0.,.274,-.23),(.875,.964,.975)),
  (26,(.419,-.115,.223),(.883,.897,1.21)),
  (27,(.633,.927,-.15),(.9,.837,1.23)),
  (28,(.772,-.112,.126),(1.11,1.074,1.04)),
  (32,(.0,.0,-.291),(.899,1.03,1.25)),
  (33,(.17,.317,.08),(.919,.86,1.013))]:
  d['v'][k]+=offset;d['scale'][k]*=ratio
 ids=np.array([i for i in range(len(d['v'])) if i not in (15,36,37)])
 for key in ('v','scale','r','index'):d[key]=d[key][ids]
 np.savez(P/'breaks.npz',**d)
def hummock():
 # Mountain rosemary, manzanita and grasses represented by clumps at
 # irregular spacing. Concentrate the largest forms in depressions.
 a=np.load(P/'windswept.npz')
 x,y,z=a['v'].T
 cut=(x<-9.71)&(y<155.)&(z>17.)
 a0={k:a[k] for k in a.files}
 a0['scale'][cut]*=(.683,.651,.598)
 a0['v'][cut,2]+=.062
 np.savez(P/'low.npz',**a0)
def additional():
 s=Sequence()
 q=np.random.default_rng(78888)
 for i,zone in enumerate((
  ((-20.,-56.6),(-8.8,-39.41),478,.078,.67,.17),
  ((-17.01,-58.4),(-10.27,-48.3),40,.671,1.863,.24),
  ((-73.6,-46.1),(-65.56,-38.8),127,.128,.617,.39),
  ((-85.521,-35.102),(-68.645,-20.341),360,.13,1.421,.35),
  ((-56.13,104.03),(-46.81,115.2),84,.13,1.421,.35),
  ((-23.,110.),(27.,131.),864,.27,1.67,.15))):
  a,b,n,lo,hi,strength=zone
  xy=q.uniform(a,b,(n,2));r=lo*(hi/lo)**q.random(n)
  height=top(xy)
  select=height>.17
  if i==3:select&=height<7.536
  if i==5:select&=normals(xy)[:,2]<.883
  scatter(s,xy[select],r[select],np.full(select.sum(),3))
 s.finish('grains')
if __name__=='__main__':gentle();hummock();additional()
