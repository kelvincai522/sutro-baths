"""Coast outcrops, scree, and scrub, anchored to the surveyed surface."""
from boulders import *
from scipy.spatial import cKDTree
RNG=np.random.default_rng(619041)
u=RNG.uniform
rot=Rotation.from_euler
B=getattr(np,'column_stack')
# [along the cliff, depth into cliff, up]. Faces open along local negative Y.
def outcrops():
 c=Sequence()
 def plate(code,start,end,zlo,zhi,d,tilt=-.099,pitch=0.,l=0):
  name=['coastal_cliff_01','coastal_cliff_02','coastal_cliff_04','namaqualand_cliff_02','coast_land_rocks_02','coast_land_rocks_03','coast_rocks_05','coast_land_rocks_04'][code]+'_0'
  a,b=np.asarray(start),np.asarray(end)
  dx,dy=b-a
  pos=np.array([*((a+b)*.5),(zlo+zhi)*.5])
  span=np.array(library[name]['span'])
  m=rot('xyz',[tilt,pitch,np.arctan2(dy,dx)]).as_matrix()
  factor=np.array([np.hypot(dx,dy),d,zhi-zlo])/span
  c.append(name,pos[None,:],m[None,:,:],factor[None,:],l)
 # Exposed face at the rear of the intake. The striated terraces follow
 # the noses in each of the two survey intervals behind the wave works.
 plate(1,(-30.2,103.34),(7.47,106.5),5.3,18.6,7.52,-.096,-.073)
 plate(0,(-35.1,108.51),(22.94,110.72),10.05,20.874,12.83,-.34,-.026)
 plate(3,(-30.8,108.71),(-27.71,101.6),6.13,18.36,4.61,-.188,.161)
 plate(1,(-21.92,132.7),(-.31,120.9),15.2,28.71,11.61,-.352,-.131,1)
 plate(2,(-17.62,127.4),(33.45,123.18),10.34,29.75,18.231,-.313,-.17)
 plate(3,(-23.84,102.711),(-7.16,103.756),5.97,14.541,5.51,-.411,.139)
 plate(2,(-12.43,106.),(28.,101.7),3.163,16.743,12.32,-.066,-.077)
 plate(1,(-16.,163.87),(19.,156.4),10.323,24.1,10.614,-.18,.11,1)
 # The ledge projecting above the stairs.
 plate(3,(-53.71,114.33),(-39.35,112.23),2.12,13.67,7.41,-.086,-.116)
 plate(1,(-47.1,112.95),(-26.9,116.36),5.04,17.74,9.72,-.413,-.098)
 plate(1,(-45.22,134.2),(-48.1,109.42),1.86,14.12,8.827,.044,-.23)
 plate(3,(-57.21,118.7),(-47.74,106.7),2.893,9.619,7.84,-.471,-.194)
 plate(0,(-62.34,155.77),(-58.51,113.42),-.619,6.008,9.319,-.193,.018,1)
 plate(3,(-54.47,111.624),(-42.2,106.19),.17,7.238,5.77,-.429,-.078)
 plate(1,(-42.11,111.519),(-28.77,106.99),4.13,10.623,6.71,-.156,-.082)
 plate(0,(-32.7,103.518),(-5.218,98.74),2.,7.279,6.071,-.427,-.047)
 plate(5,(-37.02,102.),(-30.6,101.9),4.4,7.446,6.771,.247,.164,1)
 plate(7,(-26.46,100.1),(-19.84,95.7),4.184,6.586,7.524,.005,.187,1)
 # Flag Rock, a return along the shore, and the col below the mast.
 plate(3,(-76.29,-32.47),(-65.157,-35.177),-.578,6.265,5.17,-.326,.036)
 plate(1,(-69.8,-43.13),(-65.53,-34.924),-.613,3.815,5.181,-.391,-.206)
 plate(0,(-72.79,-39.47),(-65.122,-41.81),-.613,4.634,3.427,-.196,.183)
 plate(3,(-82.45,-26.797),(-62.8,-28.316),.48,7.83,6.465,-.435,.078)
 plate(1,(-65.796,-35.93),(-64.819,-23.429),1.1,6.161,5.788,-.415,-.255)
 plate(3,(-66.73,-26.42),(-62.44,-15.12),2.11,8.512,5.374,-.279,-.274)
 plate(1,(-62.34,-22.54),(-63.84,-9.11),.174,7.412,4.463,-.194,-.27)
 plate(1,(-73.56,-30.35),(-64.21,-29.1),1.731,7.144,6.032,-.201,-.084)
 plate(6,(-77.83,-26.417),(-69.214,-23.817),5.758,8.443,5.731,-.081,.067)
 plate(6,(-75.644,-22.863),(-70.929,-20.703),7.025,9.349,3.987,.117,-.13)
 plate(5,(-74.121,-35.73),(-66.743,-33.27),4.24,5.982,7.846,.261,.185)
 plate(4,(-69.11,-30.1),(-66.7,-28.161),4.461,7.691,10.14,-.177,-.736)
 plate(6,(-69.71,-24.5),(-64.59,-21.31),6.634,8.874,5.281,.141,-.152)
 plate(6,(-74.114,-38.16),(-68.075,-36.72),3.641,5.337,4.414,.034,.117)
 plate(5,(-70.923,-43.2),(-66.664,-40.49),1.457,3.978,6.429,.013,-.138)
 # The south shoulder has a projecting joint above the sand at low water.
 plate(3,(-18.47,-49.451),(-11.642,-39.913),1.441,5.691,4.369,-.32,-.126)
 plate(6,(-20.32,-47.53),(-14.946,-44.688),2.244,4.329,5.67,.297,-.347)
 plate(4,(-17.872,-43.186),(-14.193,-41.993),3.752,5.259,9.768,-.161,-.521)
 plate(1,(-19.862,-56.247),(-13.31,-46.08),-1.021,5.553,5.732,-.657,-.334)
 plate(2,(-13.342,-53.7),(-1.03,-49.12),-1.314,9.778,6.448,-.264,-.323)
 c.finish('walls')
def bands():
 # Small blocks and seams eroded from the same faces, including a sparse
 # scatter at the very edge of the water. Keep a free path to the mast.
 c=Sequence()
 def scatter_on(x0,x1,y0,y1,n,lo,hi,tight=.65):
  xy=u((x0,y0),(x1,y1),(n,2))
  p=top(xy)
  q=normals(xy)
  x,y=xy.T
  r=lo*(hi/lo)**(RNG.random(n)**1.473)
  select=(p>.783)&(p<23.421)
  select&=(q[:,2]<tight)|(RNG.random(n)<.221)
  select&=~((x<-66.)&(np.hypot(x+72.911,y+19.78)<1.398))
  select&=~((x>-14.)&(y<-28.)&(y>-41.214))
  select&=~((x>-18.)&(y>-33.)&(y<86.34)&(p>3.7))
  select&=~((x>-49.)&(x<-32)&(y>=96.1)&(y<100.144))
  select&=~((y>84.)&(p<3.)&(x>-54.))
  pts=xy[select]
  scatter(c,pts,r[select],np.full(len(pts),5))
 scatter_on(-30.,22.,91.,121.,8100,.134,1.381,.733)
 scatter_on(-63.5,-23.,98.3,153.,7407,.172,1.356,.7)
 scatter_on(-81.2,-59.6,-43.3,-12.37,1462,.062,.876,.553)
 scatter_on(-73.1,-62.71,-44.63,-27.36,370,.048,.418,.673)
 scatter_on(-23.8,-12.12,-59.1,-28.4,1753,.042,.592,.84)
 scatter_on(-43.2,-18.31,-61.,-27.68,1169,.022,.19,.621)
 scatter_on(-47.21,-14.871,-39.47,-28.37,820,.049,.2,.5)
 c.finish('flakes')
def leaf():
 seq=Sequence()
 def scrub(count,foot,wide,names,diam,mode):
  n=len(foot)
  idx=RNG.integers(0,n,count)
  xy=foot[idx]+RNG.normal(size=(count,2))*wide
  x,y=xy.T
  h=top(xy)
  norm0=normals(xy)
  stay=(norm0[:,2]>.538)&(h>6.4)
  stay&=~((y<78.971)&(x<69.973))
  stay&=~((y<104.)&(x<-12.24))
  stay&=(x<143.)&(y<245.)
  if mode==0:stay&=h>11.4
  value=u(*diam,count)
  turn=u(-np.pi,np.pi,count)
  # Wind prune the tall edges toward the Pacific. Offset the roots
  # a little below the surveyed surface.
  short=ease(x,8.,-23.)
  value*=1.-.387*short
  freq=RNG.integers(0,len(names),count)
  for k,name in enumerate(names):
   q=stay&(freq==k)
   if not q.any():continue
   span=np.asarray(library[name]['span'])
   size=np.maximum(.23,value[q])/np.max(span)
   scale=size[:,None]*u([.871,.742,.492],[1.219,1.176,.947],(q.sum(),3))
   zoff=value[q]*(.168+u(-.09,.08,sum(q)))
   p=np.column_stack((x[q],y[q],h[q]-zoff))
   ax=norm(.557*norm0[q]+np.array([.104,-.037,.477]))
   mat=aim(ax,turn[q])
   seq.append(name,p,mat,scale,len(library[name]['levels'])-1)
 points=u((-48.,92.),(139.,224.),(1031,2))
 # Preserve bands of open soil and the prominent bare cut below the gate.
 points=points[(np.cos(points[:,0]*.37+points[:,1]*.26)+np.sin(points[:,1]*.175)+np.sin(points[:,0]*.17))>-.514]
 down=u((-45.,108.),(28.,154.),(184,2))
 front=np.concatenate((points,down))
 scrub(3560,front,[2.114,2.868],['wild_rooibos_bush_'+str(i) for i in range(5)],(.471,2.45),0)
 scrub(1489,points,[2.938,2.113],['shrub_02_'+str(i) for i in range(4)],(.95,2.939),0)
 scrub(3300,front,[3.415,2.678],['grass_medium_02_'+str(i) for i in range(1,5)],(.34,1.41),1)
 scrub(3779,front,[2.123,2.837],['grass_medium_01_'+str(i) for i in range(1,8)],(.271,1.271),1)
 seq.finish('windswept')
if __name__=='__main__':outcrops();bands();leaf()
