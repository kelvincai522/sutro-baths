from pathlib import Path
q=Path(__file__).parent
s=(q/'second-station.py').read_text()
def change(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
change('1.406,4.668,.65','1.834,5.439,.678')
change('5.459,6.445,.687','5.381,6.368,.518')
change('1.287,.0,.938','1.164,.0,.954')
change('.38,.393,.363','.288,.322,.298')
change('.746,.0','.856,.0')
change('1.911,seep','2.067,seep')
change('bank,1.323','bank,1.694')
change('(.297,.231,.211)','(.237,.182,.145)')
change('(.28,.329,.392)','(.247,.312,.373)')
change('uniform(-.198,.198)','uniform(-.126,.129)')
change('uniform(-.033,.025)','uniform(-.022,.024)')
change("  if h>.9:", """  if end.y>108.57 and h>2.4:
   # An outrigged sill at the mouths of the fissures. Knee braces open
   # over the sheared face and bear on the block immediately below them.
   bed=base-.853*Y
   bed.z=surface(bed.x,bed.y,bed.z)-.26
   seat=max(bed.z+.934,base.z+.89)
   for n in (-1.,0.,1.):
    aa=bed+.294*n*X
    lo=surface(aa.x,aa.y,aa.z)-.481
    b.box(V((aa.x,aa.y,(seat+lo)*.5)),(.292,.818,seat-lo),D.low)
   block=V((bed.x,bed.y,seat))
   b.box(block,(1.05,.937,.16),D.raw)
   b.beam(block-.274*Y+.142*Z,end-.254*Z,.148,.184,D.sill)
   b.beam(block+.081*Y+.14*Z,V((end.x,end.y+.136,seat+.14)),.23,.22,sill)
   b.barrel(block-.406*Y+.261*Z-.142*X,block-.406*Y+.261*Z+.142*X,.045,iron,12)
  if h>.9:""")
change('(.462,7.986),(.896,9.76)','(.444,7.986),(.681,9.31),(.912,9.76)')
change(' deck(crest,(1.854,1.793))', ''' deck(crest,(1.854,1.793))
 for s in (-1.,1.):
  p0=crest+s*.688*X-Y*.683
  p1=crest+s*.688*X+Y*.683
  for point in [p0,p1]:timber_post(point,10.588,.206)
  b.beam(p0-.241*Z,p1-2.276*Z,.14,.163,D.oak)
  b.beam(p0-2.36*Z,p1-.231*Z,.147,.156,D.sill)
 for side in [-1.,1.]:
  p0=crest+Y*side*.683-X*.688
  p1=p0+X*1.376
  b.beam(p0-.307*Z,p1-2.369*Z,.149,.146,D.sill)
  b.beam(p0-2.369*Z,p1-.307*Z,.149,.146,D.wet)
  b.beam(p0-2.369*Z,p1-2.369*Z,.182,.151,D.oak)''')
(q.parent/'sluice.py').write_text(s)
