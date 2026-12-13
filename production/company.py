from patrons import *
class Company:
 def __init__(self,name,offset):
  self.cast=[];self.name=name;self.seed=offset;self.r=random.Random(offset*136+29)
 def __call__(self,b,role='',**opts):
  self.seed+=1
  kw=dict(seed=self.seed,name=(role or self.name.title())+'  ·  %03d'%self.seed);kw.update(opts)
  self.cast.append((b,kw))
  return b
 def save(self):
  dump(self.name,self.cast)
  print(self.name,len(self.cast),'principals & background performers')
def north():
 c=Company('north',128)
 r=c.r
 def times():return ranges([(0,32,8),(32,47,1),(47,60,6)])
 def watch(w,x,y,a,pose,face,pitch=-7,level=P,**kw):
  return c(stand(Body(w,times()),r,(x,y,level),a,pose,(face,pitch),**kw),'The north clock • '+pose)
 def seat(w,x,a,face,pose='lap'):
  return c(sit(Body(w,times()),r,(x,80.49,P+.461),a,pose,(face,-11)), 'Club • seated')
 watch('sm00',24.14,80.096,-24,'hip',-11,-13)
 watch('sf03',25.05,80.18,-41,'bow',13)
 watch('sm11',26.22,80.01,3,'rail',-13,-7,event=(36.5,39.5,-14))
 seat('sf07',27.88,24,14)
 seat('sm03',29.21,-13,-19,'arms')
 watch('sf11',29.91,80.222,33,'speak',19,-4,gesture=(37.83,39.14),side=1)
 watch('sm02',30.783,80.124,-42,'back',-23,-5)
 watch('sm08',31.504,80.022,0,'rail',-8,-13,event=(40.2,43.2,-28))
 seat('sf06',32.37,11,-18)
 seat('sf04',33.26,-33,-6)
 seat('sm04',38.129,11,9)
 seat('sf08',39.37,-11,-21)
 watch('sf02',40.336,80.13,23,'bow',31,-8)
 watch('sm09',41.106,80.174,-27,'explain',-24,-3.2,side=1,gesture=(40.48,42.25))
 seat('sf10',42.31,13,30)
 watch('sm05',43.25,80.002,0,'rail',-21,-15)
 watch('sf01',44.377,80.38,-17,'at_rest',-6,-14)
 watch('sm10',45.569,80.444,-13,'back',15,-8)
 # The lower arcade is set back under the club.
 watch('bf02',28.33,81.541,17,'bow',-12,-4,level=D)
 watch('bf10',30.849,81.712,47,'speak',21,1,level=D)
 watch('bf05',31.826,81.668,-45,'hip',-28,-1,level=D)
 watch('bf00',39.997,81.472,0,'at_rest',-19,-13,level=D)
 watch('bf07',40.984,81.649,-15,'back',3,-2,level=D)
 c.save()
if __name__=='__main__':north()
