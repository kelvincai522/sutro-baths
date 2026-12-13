"""Performances on the clock gallery. All poses are relative to the surviving earlier animation."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector,Quaternion
from reactionpass import Actor,Pose,arc,ease,cue,pulse,xq,yq,zq
import numpy as np
here=Path(__file__).resolve().parent
names={n['seed']:n['name'] for n in json.loads((here/'geometry/perf/north.json').read_text())['people']}
ROOM=(136,139,140,141,142)
TAG='The exchange at the clock'
FIRST,LAST=951.,1074.
def vec(keys,f):
 return tuple(cue(f,[(row[0],row[j]) for row in keys]) for j in range(1,len(keys[0])))
def arm(p,side):
 k='.L' if side>0 else '.R'
 a=['Collar'+k,'Upper arm'+k,'Forearm'+k,'Hand'+k]
 return a,[p.pos(n) for n in a],[p.absolute(n) for n in a]
def support(p,original,offset=(0,0,0),tilt=None,bias=(0,0,0)):
 # Change shoulder height and the elbow pole without sliding a wrist on
 # the rail or moving a gloved hand through the fabric on the lap.
 (cl,u,el,hand),(_,a,b,c),(_,m,n,h)=original
 target=c+Vector(offset)
 A=p.pos(u)
 ray=target-A
 d=ray.length
 unit=ray.normalized()
 L=(b-a).length;R=(c-b).length
 dist=max(abs(L-R)+.00001,min(L+R-.00001,d))
 proj=(b-A)+Vector(bias)
 pole=(proj-unit*proj.dot(unit)).normalized()
 along=(dist*dist+L*L-R*R)/(2*dist)
 upper=along*unit+math.sqrt(max(0.,L*L-along*along))*pole
 fore=dist*unit-upper
 p.actor.radius=max(p.actor.radius,abs(d-dist))
 M=(b-a).rotation_difference(upper)@m
 N=(c-b).rotation_difference(fore)@n
 H=h if tilt is None else tilt@h
 p.authored[u]=p.absolute(cl).inverted()@M
 p.authored[el]=M.inverted()@N
 p.authored[hand]=N.inverted()@H
 assert (p.pos(hand)-target).length<abs(d-dist)+.00001
def event(k,p):
 f=p.frame
 if f<=FIRST or f>=LAST:return
 l,r=arm(p,1),arm(p,-1)
 if k==142:
  # The eyes arrive before the explanation. The outside arm opens to
  # indicate the pool. An intake of breath lifts one shoulder before
  # the speaker turns back for confirmation.
  y,a,c=vec([(951,0,0,0),(956,-5.8,1.9,-.4),(965,-18.1,4.3,-2.9),(973,-20.1,6.1,-2.55),
    (981,-13.3,2.1,-1.9),(989,-8.3,1.7,1.6),(996,-15.8,4.1,-1.65),
    (1007,-18.7,3.3,-.89),(1016,-13.5,2.17,-.7),(1028,1.7,1.19,.5),
    (1037,5.1,.4,.85),(1054,-2.7,1.46,-.4),(1074,0,0,0)],f)
  look=arc(f,951.,958.,985.,993.)+.78*arc(f,989.,996.,1013.,1023.)
  hand=arc(f,951.,964.,1014.,1034.)
  track=arc(f,978.,986.,988.,996.)+.832*arc(f,1013.,1027.,1038.,1069.)
  reply=arc(f,984.,996.,1005.,1024.)
  breath=arc(f,951.,963.,966.,977.)+.525*arc(f,982.,992.,995.,1009.)
  w=arc(f,951.,958.,1031.,1074.)
  p.body(y,a,c)
  p.glance(-.568*y-10.61*look+18.44*track, .61*a-3.76*look-12.64*track+1.9*reply,1.97*look-3.17*reply)
  p.eyes(-7.8,-2.46,arc(f,951.,954.,974.,979.))
  p.eyes(11.67,-8.96,arc(f,976.,979.,986.,991.))
  p.eyes(-8.16,-2.28,arc(f,987.,990.,1009.,1014.))
  p.eyes(13.2,-9.4,arc(f,1010.,1014.,1039.,1068.))
  p.blink((1018.75-1.)/24.)
  syllables=sum(u*pulse(f,t,r0) for t,u,r0 in [(957.4,1.05,1.78),(961.1,2.74,1.42),(965.3,4.983,2.39),
      (971.4,3.07,1.65),(975.3,1.83,1.25),(980.1,2.6,2.031),(988.1,2.91,1.91),(992.21,1.33,1.66),
      (1001.,1.21,1.97),(1005.92,1.63,1.82)])
  p.jaw(syllables*w)
  p.shrug(1,3.427*breath+1.9*reply,2.21*hand+3.75*track)
  p.shrug(-1,-1.13*breath+3.34*reply,2.38*look-2.11*track)
  # Rotate the speaking hand into the light, then let it fall late.
  indicate=arc(f,968.,978.,985.,998.)
  turn=arc(f,954.,965.,969.,980.)
  quiet=arc(f,1005.,1013.,1016.,1021.)
  p.add('Upper arm.L',zq(8.6*indicate-3.1*turn)@xq(-4.5*turn-5.*indicate+3.16*quiet)@yq(-6.86*indicate-2.18*turn))
  p.add('Forearm.L',zq(7.13*indicate-2.2*turn)@xq(-4.1*turn+6.973*indicate-3.84*quiet))
  p.add('Hand.L',yq(14.8*turn-16.12*indicate+9.79*reply)@zq(-6.1*turn+6.7*quiet)@xq(-5.53*reply))
  p.add('Upper arm.R',xq(-4.48*hand+1.87*indicate)@yq(4.46*look-1.74*breath))
  p.add('Forearm.R',xq(-6.11*hand+1.98*quiet))
  # Give the fingers room above the turned wooden cap as the hand
  # sweeps down. Draw the wrist back in the rest axes of this performer.
  over=arc(f,955.,968.,1017.,1031.)
  near=arc(f,968.,977.,991.,1004.)
  avoid=.040*over+.058*near
  support(p,arm(p,1),(-.454*avoid,.891*avoid,.052*over+.027*near),bias=(.033*over,.021*over,.0))
 elif k==141:
  # A delayed change of stance as she looks up from the hands to
  # his face, follows the gesture and gives a small nod in reply.
  y,a,c=vec([(951,0,0,0),(957,2.33,.7,-.1),(967,12.22,1.3,1.69),
    (976,14.16,1.97,2.03),(986,13.24,.37,1.19),(994,6.19,-1.98,-1.258),
    (1002,11.45,1.24,2.58),(1007,12.9,2.86,3.19),(1015,14.8,1.62,2.47),
    (1025,7.64,.44,.3),(1037,-6.1,2.8,-1.94),(1049,-4.85,2.729,-1.17),(1074,0,0,0)],f)
  notice=arc(f,953.,964.,982.,991.)
  reply=arc(f,994.,1005.,1015.,1028.)
  sight=arc(f,978.,989.,992.,1001.)+arc(f,1014.,1033.,1046.,1072.)
  at=arc(f,951.,966.,1018.,1056.)
  nod=pulse(f,1005.1,2.75)-.512*pulse(f,1010.,3.54)
  p.body(y,a,c)
  p.glance(-.457*y+9.22*notice+11.8*reply-13.67*sight,.76*a+3.11*notice+4.48*reply-7.15*nod-9.21*sight,-1.82*notice+5.1*reply+1.65*sight)
  p.eyes(9.71,4.24,arc(f,952.,955.,978.,983.))
  p.eyes(-10.586,-6.837,arc(f,980.,983.,992.,995.))
  p.eyes(8.741,5.2,arc(f,993.,996.,1019.,1026.))
  p.eyes(-8.25,-6.21,arc(f,1022.,1026.,1041.,1066.))
  p.blink((955.328-1.)/24.)
  p.jaw(2.1*pulse(f,1003.,1.49)+3.42*pulse(f,1008.81,2.17)+1.78*pulse(f,1013.,1.512))
  p.shrug(1,.713*notice+2.83*reply,1.839*reply+1.92*sight)
  p.shrug(-1,2.52*notice+.681*reply,2.086*notice-.817*reply)
  # The two hands remain close together. Translate the gloves as a pair.
  lift=arc(f,957.,974.,981.,997.)+.755*arc(f,990.,1008.,1013.,1037.)
  off=(.014*notice-.0134*sight,-.0167*at-.016*lift,.005*notice+.073*lift)
  support(p,l,off,bias=(.022*lift,.0087*at,.0))
  support(p,r,off,bias=(-.022*lift,.012*at,0.))
 elif k in [139,140]:
  # A separate conversation with a slower rhythm. Keep the gloved
  # hands over the lap and leave both seated hip contacts in place.
  if k==139:
   a=arc(f,951.,964.,983.,1011.);b=arc(f,978.,990.,1009.,1023.)
   c=arc(f,1000.,1018.,1032.,1069.)
   p.body(9.09*a+5.22*b-6.12*c,1.93*a-2.58*b+5.26*c,3.77*a+2.63*b-.714*c)
   p.glance(3.21*a-7.16*c,-2.65*b+3.9*c+1.89*a,-1.59*a+3.2*b)
   p.shrug(1,1.78*a,1.44*a);p.shrug(-1,1.612*b,2.018*b)
   p.jaw(3.015*pulse(f,971.,1.9)+1.811*pulse(f,975.,1.82))
   lift=arc(f,962.,978.,984.,998.)
   support(p,l,(.008*a,.0,.021*lift))
   support(p,r)
  else:
   n=arc(f,965.,986.,1009.,1029.)
   w=arc(f,951.,962.,973.,994.)+.532*arc(f,1001.,1022.,1034.,1074.)
   tilt=arc(f,981.,995.,998.,1016.)
   p.body(-10.12*n-3.68*tilt,1.3*w+2.06*n,-2.94*n+.916*w)
   p.glance(3.16*n-3.57*tilt,1.01*w+1.94*n-3.75*pulse(f,999.,4.),-3.67*tilt)
   p.shrug(-1,2.72*tilt,1.93*n)
   support(p,l);support(p,r,(-.0098*tilt,.0,.034*tilt))
 else:
  # Top hat, leaning on the rail at the left of the clock. His right
  # palm returns to the rail during this shot. Do not disturb its path.
  z=arc(f,951.,966.,971.,996.);a=arc(f,971.,989.,1004.,1024.)
  b=arc(f,1007.,1019.,1033.,1067.)
  p.body(-3.19*z+5.18*a+1.89*b,.9*z+1.47*a-2.18*b,1.36*z+3.74*a-.282*b)
  p.glance(-.86*z+12.5*a-10.44*b,3.8*a-2.36*b+2.41*z,-3.4*a+.913*b)
  p.eyes(11.42,1.62,arc(f,970.,974.,993.,1007.))
  p.eyes(-8.616,-3.66,arc(f,1003.,1007.,1034.,1067.))
  p.blink((1011.3-1.)/24.)
  p.shrug(1,.71*z-.63*a,1.21*b)
  p.shrug(-1,.91*a,.63*z)
  support(p,l);support(p,r)
def apply(sc):
 change={}
 for k in ROOM:
  person=sc.objects[names[k]]
  act=Actor(person.parent)
  assert not act.action.get(TAG)
  act.radius=0.
  moved=act.perform(k,(int(FIRST),int(LAST)),event)
  act.action[TAG]=len(moved)
  act.action.update_tag();act.rig.update_tag()
  change[k]=(len(moved),round(1000.*act.radius,3))
  print('Gallery',k,'poses',change[k],flush=True)
 return change
def verify(sc):
 return {k:sc.objects[names[k]].parent.animation_data.action[TAG] for k in ROOM}
