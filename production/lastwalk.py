"""As the camera banks, the bather steps clear of the sight line to the swimmer on the board."""
from onlookers import *
from reactionpass import cue
import damask
def banks(k,p):
 f=p.frame
 if k in [345,346]:
  delay=(7 if k==346 else 0)
  r=arc(f,1126+delay,1136+delay,1148+delay,1169+delay)
  s=arc(f,1136+delay,1145+delay,1153+delay,1171+delay)
  # A shoulder comes up and turns into the nearest spray. Retain the original sculling.
  sign=(1 if k==345 else -1)
  p.body(-12.3*r*sign,7.13*s,-8.1*r*sign)
  p.glance(sign*(7.6*r-11.6*s),-6.*s,4.76*r*sign)
  p.eyes(-2.,-3.9,s);p.blink(47.36+delay/24.,squint=.284*r)
  p.shrug(-1 if k==345 else 1,6.43*r,4.76*r)
  return
 if k==540:
  turn=arc(f,1134,1162,1214,1238)
  a=arc(f,1201,1228,1279,1331)
  b=arc(f,1262,1283,1305,1342)
  beat=pulse(f,1250.,4.1)+.735*pulse(f,1261.,3.23)
  p.body(-7.72*turn-23.12*a,4.1*turn+9.31*a-7.9*b,-3.22*turn-5.1*a+5.7*b)
  p.turn(-29.,1.37-6.2*beat,-5.3,a)
  p.eyes(-11.,2.12,arc(f,1192.,1218.,1275.,1304.))
  p.free_arm(-1,9.,11.,turn)
  p.jaw(4.82*a*beat);p.blink(50.82,52.493,54.51)
 if k==541:
  a=arc(f,1138.,1182.,1243.,1277.)
  b=arc(f,1232.,1262.,1296.,1329.)
  c=arc(f,1205.,1222.,1244.,1261.)
  p.body(16.38*a+8.3*b,6.9*a-4.1*b,5.49*a+5.34*c)
  p.turn(24.9,-4.63+3.14*c,7.4,a)
  p.glance(4.61*b,-2.28*b,-4.33*b)
  p.eyes(7.,3.08,a)
  p.reach(1,(.147,-.277,.354+.038*pulse(f,1233.,5.6)),c,spin=43.,flex=-3.4,lift=3.62,protract=8.37)
  p.jaw(3.83*c)
  p.blink(50.61,52.741)
 if k==542:
  # Both hands are locked behind his back, keep the two elbows together as he leans.
  a=arc(f,1085,1137,1211,1246)
  b=arc(f,1196.,1240.,1278.,1317.)
  c=arc(f,1267.,1301.,1327.,1350.)
  p.body(-12.11*a+14.13*b,10.3*a+18.91*b-1.63*c,-5.7*a+6.8*b)
  p.turn(-28.,7.6,5.68,a)
  p.turn(13.41,-9.12,-4.6,b)
  p.eyes(4.,-8.6,b)
  p.glance(-16.2*c,6.67*c,-2.28*c)
  p.blink(50.61,52.29,54.47)
 if k==543:
  # The figure beside the steel ladder turns to the man with the towel.
  a=arc(f,1092.,1161.,1193.,1228.)
  b=arc(f,1171.,1216.,1266.,1310.)
  d=arc(f,1237.,1250.,1273.,1295.)
  p.body(-13.75*a+12.8*b,6.5*a+7.4*b,5.8*a-5.1*b)
  p.turn(-24.,-3.4,7.,a)
  p.turn(17.,-8.7,5.51,b)
  p.eyes(9.3,-3.2,b)
  p.reach(-1,(.255,-.416,.321+.046*pulse(f,1262.,4.7)),d,pole=(.52,.87,-1.),spin=31.,flex=3.,lift=3.27,protract=7.62)
  p.free_arm(-1,6.8,4.3,(1.-d)*b)
  p.jaw(4.72*d)
  p.blink(49.45,51.94)
 if k==547:
  a=arc(f,1036,1092,1158,1208)
  b=arc(f,1114,1131,1157,1171)
  p.body(31.47*a,7.34*a+5.32*b,-7.01*a)
  p.turn(28.,3.8*b-6.,4.67,a)
  p.eyes(11.,1.77,a)
  p.blink(46.547)
 if k==548:
  a=arc(f,1022.,1070.,1137.,1217.)
  b=arc(f,1089.,1113.,1145.,1167.)
  h=arc(f,1102.,1119.,1140.,1156.)
  p.body(-26.471*a,7.32*a-2.7*b,-7.8*b)
  p.turn(-16.,4.4-7.16*pulse(f,1136.,3.68),-3.8,b)
  p.reach(1,(.237,-.411,.398-.071*pulse(f,1134.18,6.2)),h,spin=14.,flex=-5.,lift=7.34,protract=6.3)
  p.free_arm(1,5.1,4.4,a*(1.-h))
  p.shrug(-1,3.9*h)
  p.eyes(-6.,-2.,b);p.jaw(6.47*h)
  p.blink(45.92,47.32)
 if k==549:
  a=arc(f,1003,1067,1144,1212)
  b=arc(f,1088,1136,1151,1187)
  p.body(-6.7*a,10.1*a+4.7*b,3.8*b)
  p.turn(22.17-37.1*b,-4.-5.*b,4.3,a)
  p.eyes(-6.,-5.,a);p.blink(44.126,46.79)
 if k==550:
  a=arc(f,1003,1067,1144,1212)
  b=arc(f,1103,1127,1151,1187)
  p.body(17.5*a,5.49*a,5.07*a-5.14*b)
  p.turn(27.3-14.8*b,1.-9.*b,3.28,a)
  p.eyes(7.,-2.,a)
  p.free_arm(-1,7.21,9.17,b)
  p.blink(45.53)
 if k==551:
  a=arc(f,1033,1087,1147,1191)
  p.body(-14.1*a,11.41*a,-6.3*a);p.glance(-7.7*a,-10.*a,2.3*a)
 if k==615:
  a=arc(f,1063,1094,1133,1157)
  p.body(-13.7*a,11.4*a,-7.1*a)
  p.glance(5.13*a,-4.67*a,4.71*a)
  p.shrug(1,5.7*a,-4.*a)
 if k==614:
  a=arc(f,1063,1101,1136,1163)
  b=arc(f,1112,1137,1153,1170)
  p.body(18.77*a,4.91*b,8.33*a)
  p.glance(16.7*a,-1.2*a,-4.78*b)
  p.eyes(6.7,2.1,b)
  p.reach(1,(.135,-.255,.33),b,spin=61.,flex=.9,lift=4.3,protract=5.14)
  p.free_arm(1,4.56,6.34,a*(1.-b))
  p.blink(46.45)
def play_late(sc):
 for k in (540,541,542,543,547,548,549,550,551,614,615,345,346):
  play(sc,k,(980,1360) if k in (540,541,542,543) else (980,1234),banks)
 # The springboard and the railing behind it had aligned in projection. Leave a clear lane.
 for k,sz,d in [(543,(.944,.962,1.041),(.36,.572)),(548,(1.061,1.093,1.031),(-.147,.21)),
  (547,(.937,.934,.958),(.112,-.062)),(549,(1.077,1.137,.958),(.027,-.23)),
  (550,(.966,.983,1.068),(.264,.09)),(551,(1.072,1.084,1.032),(.108,-.177))]:
  place(actor(sc,k),964,978,1.23,*sz,*d)
 return 13
def dress(sc):
 p={610:(.968,.884,.818),611:(.982,.978,.935),620:(.898,.856,.763),621:(1.084,1.033,.952),622:(.97,.928,.88),623:(.857,.793,.768),614:(.906,.876,.812),615:(1.024,1.009,1.067),626:(.891,.854,.749),627:(1.011,.991,.987),549:(.856,.87,.83),548:(1.09,.967,.947),550:(.869,.819,.717),551:(1.044,1.018,.967),552:(.946,.961,.988)}
 for k in (610,611,620,621,622,623,614,615,609,612,613,626,627,540,541,542,543,544,545,546,547,548,549,550,551,552,628,629,605,345,346,344,335,451,449,450):
  o=actor(sc,k)
  f0,f1=(888,958) if k in [628,629,626,627] else (939,1024)
  if k in p:skin(o,k,(f0,f1),p[k],.95)
  if k in [610,611,620,621,622,623]:dyes(o,k,(f0,f1),{610:(.879,1.364,1.382),611:(.724,.798,1.096),620:(.869,1.222,1.24),621:(1.49,.941,.848),622:(1.099,.957,.87),623:(.932,1.156,.976)}[k],.787+.183*(k%2))
  damask.tailor(sc,k,[(1.,0.),(f0,0.),(f1,1.),(1442.,1.)],1.03 if k in [610,611,620,621,542] else .89)
 sc.frame_set(1);bpy.context.view_layer.update()
 return 36
def apply(sc):
 assert play_late(sc)==13
 return dress(sc)
