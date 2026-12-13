"""The motion observers make when the gymnast comes down from the rings."""
from onlookers import *
from reactionpass import Actor,arc,pulse,cue
import scarf,fitted,sunpeople
from math import sin
def chorus(k,p):
 f=p.frame
 if k==546:
  # The seated man follows the swing before looking at his neighbor.
  a=arc(f,520,550,583,605)
  b=arc(f,580,599,611,632)
  p.body(-6.3*a,7.7*a-3.5*b,4.31*a-6.38*b)
  p.glance(7.11*a,4.7*a-5.7*b,-3.14*a)
  p.blink(23.98)
 elif k==547:
  a=arc(f,506,536,564,588)
  b=arc(f,562,588,607,633)
  p.body(11.5*a-24.2*b,7.14*a+12.97*b,5.1*a-6.11*b)
  p.turn(6.67,-13.1,-6.8,a)
  p.turn(-24.6,24.-19.*arc(f,589,606,617,638),-8.,b)
  p.eyes(-10.,3.,b);p.free_arm(-1,6.7,4.78,b)
  p.blink(23.2,25.44);p.jaw(4.13*arc(f,582,597,601,623))
 elif k==548:
  # The loose towel moves with the collar. One hand has been pointing to the rings.
  a=arc(f,508,531,557,573)
  b=arc(f,546,575,599,617)
  c=arc(f,592,612,621,648)
  p.body(17.6*a+18.5*b-9.5*c,6.3*a-5.53*b+13.1*c,-7.57*b+7.*c)
  p.turn(28.54,8.07,5.,a)
  p.turn(9.76,18.4-22.8*arc(f,595,611,622,643),-4.6,b)
  p.eyes(8.7,4.,b)
  p.free_arm(1,5.8,5.6,b)
  p.shrug(1,3.9*c)
  p.blink(22.67,25.33);p.jaw(3.9*arc(f,562,578,581,599))
 elif k==549:
  a=arc(f,490,524,574,602)
  b=arc(f,571,592,621,648)
  dip=arc(f,593,610,624,653)
  p.body(-24.21*a+18.91*b,7.43*a+16.97*dip,-5.33*a+6.49*b)
  p.turn(12.17,-13.,-4.,a)
  p.turn(26.73,16.9-17.*dip,5.61,b)
  p.eyes(11.33,5.-9.*dip,arc(f,566,588,615,645))
  p.blink(23.341,26.29)
 elif k==550:
  a=arc(f,510,539,568,596)
  b=arc(f,543,581,626,647)
  c=arc(f,596,612,624,654)
  p.body(21.02*a-8.61*b,6.81*a+4.06*b+7.86*c,7.36*a-4.9*b)
  p.free_arm(-1,6.21,8.43,b)
  p.glance(14.3*a,-5.2*a-8.71*c,7.4*b)
  p.eyes(7.,-2.,a)
 elif k==551:
  a=arc(f,518,544,592,616)
  b=arc(f,574,602,625,654)
  p.body(-18.1*a-4.*b,7.3*a+9.7*b,-5.6*b)
  p.turn(-35.,7.63,-5.24,a)
  p.eyes(-13.,-1.7,a)
  p.free_arm(-1,9.7,5.5,b)
  p.glance(4.*b,-7.3*b,-4.33*b)
  p.blink(24.87)
 elif k==552:
  a=arc(f,509,542,594,622)
  b=arc(f,579,592,630,655)
  h=arc(f,592,609,618,642)
  p.body(-13.33*a+11.*b,9.32*a+7.72*h,-6.7*a+2.3*b)
  p.turn(-22.,-3.24,5.73,a)
  p.eyes(-8.,-1.,a)
  p.reach(-1,(.223,-.354,.326-.048*pulse(f,617.,6.5)),b,spin=-13.2,turn=7.3,protract=8.,lift=4.3)
  p.free_arm(-1,5.8,4.2,(1.-b)*a)
  p.glance(-1.7*h,-7.33*h,-4.9*h)
  p.jaw(4.33*b)
  p.blink(23.3,25.69)
 elif k==553:
  a=arc(f,517,541,568,589)
  b=arc(f,552,584,602,625)
  c=arc(f,591,607,628,655)
  p.body(14.3*a-21.8*b,4.7*a-2.76*b+11.91*c,5.6*a+5.2*c)
  p.turn(27.67,4.,-5.,a)
  p.glance(-11.3*b,9.6*b-5.7*c,4.91*c)
  p.eyes(-12.2,-3.,b);p.blink(24.31,26.26)
 elif k==554:
  a=arc(f,491,525,574,601)
  b=arc(f,559,590,631,661)
  p.body(24.7*a+12.8*b,7.31*a-2.4*b,3.13*b)
  p.turn(31.,-3.,-5.73,a)
  p.turn(12.,-6.9,4.6,b)
  p.eyes(9.5,-5.,b);p.blink(25.64)
 elif k==555:
  a=arc(f,520,566,612,651)
  b=arc(f,590,612,628,666)
  p.body(-18.92*a,5.31*a+15.3*b,-6.31*a)
  p.turn(-17.,9.18-15.2*b,5.,a)
  p.eyes(-8.7,5.,a)
 elif k in (556,557,558,559,560):
  a=arc(f,530.,553.+(k-556)*6.,607.+(k-556)*2.,652.+(k-556)*3.)
  b=arc(f,593.+(k-556)*2.8,610.+(k-556)*2.3,630.,669.)
  if k==556:
   p.body(-14.71*a,6.2*a+8.4*b,-4.6*b);p.glance(-11.3*a,6.3*a-7.8*b,-3.*a)
   p.free_arm(1,5.88,9.53,a)
  if k==557:
   p.body(17.1*a,6.4*a,5.36*a);p.turn(29.,-1.31,-5.14,a)
  if k==558:
   p.body(-9.31*a,7.72*a+7.9*b,3.21*b);p.glance(-15.73*a,-8.63*b,3.11*b)
  if k==559:
   p.body(-32.91*a,7.24*a,-7.21*a);p.turn(-39.17,3.5,4.61,a)
   p.reach(1,(.174,-.274,.311),b,spin=66.,flex=-6.7,protract=7.,lift=6.)
  if k==560:
   p.body(-13.*a,7.92*a,-5.91*a);p.turn(-13.,-6.14,8.31,b)
def standing(sc,k,size,move,end):
 # Before the underwater interval these people are seen only in long shot.
 o=actor(sc,k);r=o.parent
 ac=r.animation_data.action
 for i in range(3):
  v=ac.fcurves.find('scale',index=i)
  if v is None:
   v=ac.fcurves.new('scale',index=i)
   fitted.edit(v,[(1,size[i]),(end,size[i]),(668.,1.),(1440.,1.)],'LINEAR')
  else:
   assert abs(v.evaluate(668)-1.)<.0001
   fitted.edit(v,[(1,size[i]),(end,size[i]),(668.,1.),*[(q.co.x,q.co.y) for q in v.keyframe_points if q.co.x>668.]],'LINEAR')
  c=ac.fcurves.find('location',index=i)
  vals={q.co.x:q.co.y for q in c.keyframe_points}
  for f in (1.,end,668.):vals[f]=c.evaluate(f)
  rows=[]
  for f,y in vals.items():
   m=min(1.,max(0.,(668.-f)/(668.-end)))
   shift=move[i] if i<2 else (y-1.23)*(size[2]-1.)
   rows.append((f,y+m*shift))
  fitted.edit(c,rows,'LINEAR')
 ac.update_tag();r.update_tag()
def apply(sc):
 company().update(sunpeople.roster)
 for k in range(546,561):play(sc,k,(456,671),chorus)
 for k,sz,offset,end in [
  (547,(1.054,1.032,.979),(.191,-.062),634.),
  (548,(.931,.911,.958),(.027,.23),637.),
  (549,(1.071,1.033,1.024),(.012,-.161),645.),
  (550,(.963,.988,1.064),(.092,.046),646.),
  (551,(1.122,1.092,1.008),(.15,-.153),651.),
  (552,(.96,.923,.96),(.045,.14),655.),
  (553,(1.062,1.124,1.035),(.15,.14),660.),
  (554,(.943,.986,.973),(-.096,-.028),663.)]:
  standing(sc,k,sz,offset,end)
 for k,end in [(548,648),(480,333)]:
  ob=scarf.wrap(sc,k,(2,end))
  fitted.show(ob,[(1,0.),(end,0.),(end+1,1.),(1440.,1.)])
 sc.frame_set(1);bpy.context.view_layer.update()
 return 15
