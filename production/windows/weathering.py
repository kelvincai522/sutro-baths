from pathlib import Path
P=Path(__file__).resolve().parent
a=(P/'outcrop-test.py').read_text()
def sub(b,c):
 global a
 assert b in a,b
 a=a.replace(b,c,1)
sub("leaf='shrub' in name","leaf=name.startswith(('shrub','grass','wild_rooibos'))")
sub("if leaf:tint=(.725,.699,.578)","""if leaf:tint=(.819,.698,.503) if 'shrub' in name else (.795,.799,.717)
 if 'cliff' in name:tint=(.438,.558,.708) if 'namaq' in name else (.587,.627,.761)""")
sub("base=a('diff',1268)","""base=a('diff',1268)
 dry=a('dry_diff',1691) if name.startswith('grass') else None""")
sub("faded=rgb(t,'MULTIPLY',base,tint,1.,-1563,1325)","""pigment=rgb(t,'MIX',base,dry,.571,-1791,1597) if dry is not None else base
 faded=rgb(t,'MULTIPLY',pigment,tint,1.,-1563,1325)""")
sub("a0=mix(t,base.outputs['Alpha'],air,tree,663,644)","""mask=a('alpha',442)
  mask.location=(-632,-741)
  f=smooth(t,mask,.313,.695,x=-369,y=-686)
  a0=mix(t,f,air,tree,663,644)""")
sub("heath=rgb(t,'MULTIPLY',c4,(.794,1.161,.782),1.,-1700,-2015)","""ht=rgb(t,'MULTIPLY',c4,(.553,.691,.603),1.,-1793,-2015)
  valley=noise(t,v,.079,5.642,.631,-1814,-2475)
  fall=ramp(t,valley,[(.223,(.287,.354,.328)),(.438,(.513,.648,.544)),(.526,(.869,.794,.613)),(.642,(1.163,1.037,.913)),(.828,(1.987,1.796,1.43))],-1548,-2311)
  heath=rgb(t,'MULTIPLY',ht,fall,1.,-1309,-2017)""")
sub("(.852,.931,1.001)","(.778,.914,1.056)")
sub("-.000163","-.0001227")
sub("coast=rgb(t,'MIX',(.124,.173,.225),(.275,.284,.249),noise0,-390,-190)","""soft=rgb(t,'MIX',(.099,.151,.212),(.226,.284,.291),noise0,-709,-620)
 q=vec(t,'DOT_PRODUCT',n,(-.771,-.383,.508),-1244,-836)
 slope=smooth(t,q,-.17,.683,.283,1.65,-936,-851)
 hill=rgb(t,'MULTIPLY',soft,slope,1.,-372,-533)
 coast=rgb(t,'MIX',hill,(.217,.277,.296),.309,-390,-190)""")
a+="""
def stacks():
 instance_field('walls','Fractures • the overhangs and wave works',COAST)
 instance_field('flakes','Scree • blocks at the foot of the cliff',COAST)
 instance_field('windswept','Sea grass and coastal scrub',COAST)
"""
(P/'outcrop.py').write_text(a)
a=(P/'boil-reef.py').read_text()
sub("126.,4892.,.0,.943","319.,7061.,.0,.807")
sub("base1=blend(t,.137,.316,far,937,161)","base1=blend(t,.161,.324,far,937,161)")
sub("(.786,.966,1.154)","(.623,.782,.941)")
sub("normal=bump(t,offshore,.557,mixn,628,-243,a1)","""# Oblique swell footprints in the distance. A coarser normal
 # integrates the chop which projects to a pixel or less.
 anc=bump(t,offshore,.636,mixn,628,-243,a1)
 widecap=noise(t,off,.0534,3.33,.625,-742,-1854,gnaw)
 medium=noise(t,off,.1589,1.095,.633,-743,-2384,gnaw)
 rl=calc(t,'MULTIPLY_ADD',widecap,3.26,medium,x=-156,y=-2182)
 wc=smooth(t,d,116.,344.,0.,.946,-89,-1668)
 normal=bump(t,rl,.84,wc,864,-399,anc)""")
sub("f=mix(t,amt,shadow,sea,2576,924)","""# Long streaks of white wind foam just outside the break. Keep
 # the more distant band dark under the low cloud.
 hi=noise(t,off,.182,3.342,.631,1644,-1518,gnaw)
 n1=calc(t,'MULTIPLY_ADD',hi,.739,widecap,x=2082,y=-1281)
 wc1=smooth(t,n1,1.092,1.264,0.,.872,2372,-1241)
 wp=calc(t,'MULTIPLY',wc1,wc,x=2627,y=-1172)
 surf=luminous(t,(1.463,1.731,2.119),2345,-838)
 spray=mix(t,wp,shadow,surf,2719,578)
 f=mix(t,amt,spray,sea,2936,924)""")
sub("finish(t,f,x=2890","finish(t,f,x=3189")
(P/'boil.py').write_text(a)
