"""Rebuild worn joinery and hardware from the previous proof, including the bend at the intake."""
from pathlib import Path
p=Path(__file__).resolve().parent.parent
s=(p/'drydock.py').read_text()
def change(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
change('sample=rand0.choice','''sample=rand0.choice
fitting=random.Random(2224986)''')
change(' p=bsdf(t,mix0,reflect,met,normal=height,coat=.04)', '''  # Rust bleeds down from the fastenings. Its strength depends on
  # exposure to wave spray, and on the joint above each length of timber.
  source=vec(t,'MULTIPLY',v,(1.78,1.95,.549),-2180,3895)
  churn=tex(t,SOURCE/'rusty_painted_metal_Diffuse.jpg',source,True,False,-1919,3911)
  grey=node(t,'ShaderNodeRGBToBW',-1659,3917)
  connect(t,grey,0,churn)
  grain=smooth(t,grey,.024,.346,.99,.026,-1359,3892)
  foot=smooth(t,pos,5.76,9.336,.97,.023,-1647,4453)
  section=calc(t,'MULTIPLY_ADD',foot,.749,stain,x=-1285,y=4332)
  local=calc(t,'MULTIPLY_ADD',runs,.374,section,x=-987,y=4093)
  scale1=calc(t,'MULTIPLY',local,grain,x=-633,y=4042)
  rain=smooth(t,scale1,.263,.936,.006,.619,-417,3901)
  mix0=rgb(t,'MULTIPLY',mix0,(.376,.253,.166),rain,57,2198)
  height=bump(t,rain,.0081,.382,-92,-537,height)
  reflect=calc(t,'MULTIPLY_ADD',rain,.114,reflect,x=-62,y=653)
 p=bsdf(t,mix0,reflect,met,normal=height,coat=.04)''')
change(' scum=noise(t,co.outputs[\'UV\'],1.94,2.2,.64,-2420,-170)', ''' # Adjacent lights were glazed at different times. Draw the
 # waves in the sheet through the rolled glass, across the UV seams.
 local0=vec(t,'MULTIPLY',v,(.543,.912,1.237),-3202,-781)
 local1=vec(t,'ADD',local0,(.589*index,.116*index,-.649*index),-2951,-691)
 scum=noise(t,local1,1.434+.124*index,2.714,.689,-2420,-170)
 if not roof:
  panel=split(t,v,-3111,3037)[2]
  low=smooth(t,panel,6.26,11.76,1.,.0,-2826,3023)
  # Spray mist settles on the low lights. Keep the upper lights cool
  # and bright, with a few clearer replacements and a clouded group.
  dirt=calc(t,'MULTIPLY_ADD',wash0,.843,long,x=-2202,y=2741)
  run=smooth(t,dirt,.772,1.161,.0,.612,-1784,2894)
  portion=calc(t,'MULTIPLY',low,run,x=-1467,y=2866)
  hue=[.819,1.072,.893,1.263,.597,.779,1.482,1.096,.719][index]
  a0=calc(t,'MULTIPLY_ADD',dust,hue,portion,x=-935,y=2447)
  dust=calc(t,'MINIMUM',.761,a0,x=-687,y=1791)
  film=calc(t,'MULTIPLY_ADD',dust,.189,film,x=-774,y=-597)
  film=calc(t,'MULTIPLY',film,.563+.044*index,x=-458,y=-527)''')
change('waviness=bump(t,scum,.015,.327','waviness=bump(t,scum,.0181,.493')
change('a=uniform(-.0075,.0075);c0=uniform(-.008,.008)','a=uniform(-.0097,.0097);c0=uniform(-.0101,.0101)')
change('    if lift:\n     top=', '''    if (j,k) in ((3,8),(5,11),(6,8),(10,8),(11,11)) and i in {3,4,5}:
     lift={3:.293,5:.167,6:.21,10:.244,11:.199}[j]
    if lift:
     top=''')
change('     g.box(low,(.051,.618,.048),D.soffit)','''     g.box(low,(.051,.603,.048),D.soffit)
     # Latch and hinges cast distinct slivers on the sash in side light.
     g.box((low[0]-.018,low[1]-.09,z+.021),(.051,.117,.061),D.iron)
     for t in (j0+.096,j1-.096):
      g.box((top[0]-.056,t,z+.873),(.067,.111,.042),D.iron)''')
change('  for k in range(41):','''  # The copper fillet and its flat heads at the foot of the lights.
  g.box((x-.322,c,6.112),(.093,6.6,.083),D.zinc)
  for k0 in range(12):
   c0=y+.232+.591*k0
   g.barrel((x-.351,c0,6.112),(x-.393,c0,6.112),.0185,D.rust,7)
   if not blind and not k0%3:
    z=8.787+2.64*fitting.randrange(3)
    g.box((x-.275,c0,z+.017),(.036,.09,.191),D.zinc)
    for dz in (-.051,.061):
     g.barrel((x-.293,c0,z+dz),(x-.319,c0,z+dz),.017,D.iron,7)
  for k in range(41):''')
change(" D.sill=photo('Sea-worn", """ D.wet=photo('Creosote • old brace','dark_wood','#766450',s=3.729,rough=.554,power=.474,fac=.785,lum=2.695,wear=.387)
 D.split=photo('Replaced in redwood','rough_wood','#a88964',s=1.863,rough=.777,power=.427,fac=.672,lum=2.874,wear=.319)
 D.steel=photo('Oxide and scale on the rail','rusty_painted_metal','#544739',s=1.74,rough=.478,power=.576,fac=.732,lum=2.166,metal=.432,wear=.178)
 D.sill=photo('Sea-worn""")
change('  angle=dirs[i].to_2d().angle_signed(V((1.,0.)))','''  # The cross-tie and the cap of each bent run normal to the
  # tangent at that station, including the curve out to the reservoir.
  angle=-atan2(dirs[i].y,dirs[i].x)
  assert (rv(-angle)@X).dot(dirs[i])>.99999''')
change('   b.box(p,(width,uniform(.184,.257),.164),sample((D.oak,D.sill)),-angle+uniform(-.04,.04),tex=(uniform(0,2.1),uniform(0,4.)))','''   use=sample((D.oak,D.sill))
   if i in (6,18,20,44,46,110,152,154,190,224,242,244,320):use=D.split
   elif fitting.random()<.347:use=D.wet
   # Preserve the variation in the ends of the hewn sleepers.
   theta=-angle+uniform(-.036,.036)
   b.box(p,(width,uniform(.184,.257),.164),use,theta,tex=(uniform(0,2.1),uniform(0,4.)))
   for offset in (-.446,.446):
    for side in (-.096,.098):
     pos=corner(i,offset+side,-.013)
     b.box(pos,(.075,.179,.039),D.steel,theta)
     g.barrel(pos,pos+Z*.051,.023,D.iron,6)''')
change('    b.beam(corner(i,sign*.652,-.412),corner(j,sign*.652,-.412),.268,.346,D.oak,tex=(uniform(.2,1.3),uniform(.1,4.8)))','''    use=([D.wet,D.oak,D.sill,D.wet,D.oak,D.oak][(i//12+int(sign))%6] if i<268 else D.wet)
    if i in (72,76,80,216,220):use=D.split
    b.beam(corner(i,sign*.652,-.412),corner(j,sign*.652,-.412),.268,.346,use,tex=(uniform(.2,1.3),uniform(.1,4.8)))
    if i%12==0:
     for dy in (-1,1):
      station=min(n-1,max(0,i+dy))
      pos=corner(station,sign*.797,-.421)
      # Fish plates over the scarf, interrupted where timber was renewed.
      if fitting.random()>.16:
       b.box(pos,(.039,.197,.281),D.steel,-angle)
       for h in (-.081,.084):
        g.barrel(pos+h*Z,pos+h*Z+.054*dirs[station]*sign,.032,D.iron,6)''')
change('    q.beam(corner(i,s,-.046),corner(j,s,-.046),.277,.074,D.sill if uniform(0,1)<.651 else D.oak,tex=(uniform(.1,2.4),uniform(.18,5.29)))','''    use=D.sill if uniform(0,1)<.631 else D.oak
    worn=fitting.random()
    if j0 in (0,6) and worn<.32:use=D.wet
    if .822<worn<.873:use=D.split
    h=fitting.uniform(-.049,-.041)
    q.beam(corner(i,s,h),corner(j,s,h),fitting.uniform(.259,.282),.074,use,tex=(uniform(.1,2.4),uniform(.18,5.29)))''')
change('     q.barrel(end,v-Z*.566,.224,D.sill if i%4 else D.oak,12,.203)','''     use=fitting.choices((D.oak,D.wet,D.sill),(.314,.529,.157))[0]
     r0=fitting.uniform(.192,.232)
     q.barrel(end,v-Z*.566,r0,use,12,r0*.938)
     yv=(v-Z*.566).lerp(end,.101)
     q.barrel(yv,yv-Z*.117,r0+.019,D.steel,15)
     out=dirs[i]*sign
     g.barrel(yv-.046*Z+out*(r0-.013),yv-.046*Z+out*(r0+.069),.043,D.rust,6)''')
change('     if i+12<n:\n      q.beam(v-Z*.659,corner(i+12,sign*.652,-2.353),.165,.16,D.oak)','''     if i+12<n:
      used=fitting.choices((D.wet,D.oak,D.sill),(.396,.346,.258))[0]
      if i in (60,156,168,312):used=D.split
      p1=v-Z*.659
      p2=corner(i+12,sign*.652,-2.353)
      q.beam(p1,p2,.165,.16,used)
      if i in (36,84,132,144,216,240,264,288,312,348):
       q.beam(corner(i,sign*.802,-2.387),corner(i+12,sign*.802,-.699),.154,.148,D.wet)
      if i in (60,156,168,216,312):
       # Bolted cheeks on the repaired knees.
       a=p1.lerp(p2,.072)+out*.135
       b0=p1.lerp(p2,.366)+out*.135
       q.beam(a,b0,.092,.208,D.oak)
       for u in (.18,.79):
        hub=a.lerp(b0,u)
        g.barrel(hub,hub+out*.093,.043,D.iron,7)''')
(p/'shopfront.py').write_text(s)
(p/'timberend.py').write_text((p/'waterside.py').read_text().replace('from drydock import','from shopfront import'))
