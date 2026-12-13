"""The sun deck, seen from the end gallery. Place the remaining pairs in
groups and give each a small incident before the camera passes the beam."""
import numpy as np,bpy
from islanders import Marks,arc,ease,pulse,clasp
from sundeckstances import marks
from fitted import edit
from onlookers import actor,company
from sunpeople import roster
def blocking(r,position):
 # Nonuniform stature and shoulder breadth in the actor's own frame. Keep
 # each sole at deck level. Return while wholly behind the moving camera.
 act=r.animation_data.action
 sx,sy,sz,dx,dy=position
 for i,z in enumerate((sx,sy,sz)):
  c=act.fcurves.find('scale',index=i)
  if c is None:c=act.fcurves.new('scale',index=i)
  else:assert max(abs(c.evaluate(f)-1.) for f in [1.,170.,425.])<.0001
  edit(c,[(1.,z),(374.,z),(409.,1.),(425.,1.),*[(q.co.x,q.co.y) for q in c.keyframe_points if q.co.x>425.]],'LINEAR')
  c=act.fcurves.find('location',index=i)
  tmp=[(p.co.x,p.co.y) for p in c.keyframe_points]
  assert all(q.interpolation=='LINEAR' for q in c.keyframe_points)
  tmp+= [(f,c.evaluate(f)) for f in [374.,409.,425.]]
  seq=[]
  for f,v in tmp:
   amount=ease(f,409,374)
   ofs=dx if i==0 else dy if i==1 else (v-1.23)*(sz-1.)
   seq.append((f,v+amount*ofs))
  edit(c,seq,'LINEAR')
 act.update_tag()
 r.update_tag()
def sun(inx,p):
 f=p.frame
 if inx==499:
  # A walker hears the greeting, turns and lifts a hand. Let the forward
  # swing of his arm become the beginning of the gesture.
  greet=arc(f,48,72,88,114)
  turn=arc(f,35,68,84,118)
  swing=pulse(f,72.5,4.7)-.84*pulse(f,81,4.1)
  p.weight(-16.3*turn,3.61*greet,-3.3*turn,free=(1,-1))
  p.watch(513,(40,61,84,111),gaze=.816,cant=4.3,nod=-5.7*pulse(f,67.3,4.1))
  p.reach(-1,(.318+.049*swing,-.313,.614+.061*swing),greet,
          lift=9.,protract=10.,pole=(1.,.49,-1.),spin=-62.,flex=-13.,turn=5.*swing)
  p.lids(52,138)
 elif inx==503:
  # He is standing with his hands behind his back, listening.
  bend=arc(f,-13,12,48,79);glance=arc(f,47,79,123,162)
  tilt=pulse(f,46.1,5.2)+.51*pulse(f,54.2,4.6)
  p.weight(6.6*bend-26.1*glance,10.3*bend+1.91*tilt,
           -5.6*bend+3.73*glance,fixed=clasp(ease(f,191.,148.),-1.))
  p.watch(504,(-30,-3,47,81),cant=-4.8,nod=-5.7*tilt)
  p.watch('cove',(56,77,121,159),gaze=.773,cant=4.2)
  p.say((41.8,3.6,3.1),(47.8,2.5,3.),(53.2,2.9,3.17))
  p.lids(34,95)
 elif inx==504:
  tell=arc(f,-21,-4,31,73)
  check=arc(f,82,116,139,176)
  lift=pulse(f,17.2,4.41)+.6*pulse(f,28.,3.2)
  p.weight(-4.3*tell+23.1*check,3.7*tell+6.3*check,-4.1*tell-3.8*check,free=(1,-1))
  p.clear(1,4.,7.,ease(f,185,141))
  p.clear(-1,7.,5.,ease(f,184,137)*(1.-tell))
  p.reach(-1,(.253,-.293-.056*lift,.245+.061*lift),tell,
          spin=55.,flex=5.+11.*lift,protract=4.,lift=3.)
  p.watch(503,(-23,-3,78,119),cant=5.3,nod=-3.7*lift)
  p.watch('cove',(81,117,138,174),cant=-4.3)
  p.say((11.,3.2,4.),(17.7,4.1,3.),(24.2,2.1,2.),(29.2,3.1,3.5))
  p.lids(51,82)
 elif inx==505:
  # At the end of the tank, the solitary bather watches the board.
  w=ease(f,136,105);lean=arc(f,6,33,61,85)
  p.weight(21.8*lean,7.81*lean,-5.13*lean)
  p.watch('cove',(-36,-1,77,127),cant=-6.3,nod=3.2*pulse(f,55,6.31))
  for s in (-1,1):
   p.reach(s,(-.066,-.303-.036*lean,.216+.051*s-.023*lean),w,
           pole=(1.14,-.19,-1.),spin=-6.,flex=-3.,protract=13.,lift=1.5)
  p.lids(59)
 elif inx==509:
  turn=arc(f,-17,21,73,116)
  w=arc(f,1,26,45,77)
  beat=pulse(f,31.4,4.7)
  p.weight(29.3*turn-12.7*w,-5.2*turn+2.3*beat,4.4*turn,fixed=(-1,1))
  p.reach(1,(.201,-.301-.061*beat,.328+.047*beat),w,
          pole=(.72,.33,-1.),spin=49.,flex=4.+9.*beat,turn=3.5,protract=8.,lift=3.)
  p.watch(510,(-21,9,67,127),cant=-4.7,nod=-7.*beat,gaze=.721)
  p.lids(22,78)
  p.say((24.,2.,2.2),(32.,4.51,3.2),(37.4,2.6,3.3))
 elif inx==510:
  see=arc(f,12,35,66,101)
  look=arc(f,56,86,100,132)
  laugh=pulse(f,60.2,4.3)+.72*pulse(f,68.6,3.9)
  p.weight(-28.71*see,9.7*see-5.25*laugh-6.4*look,3.47*see-5.*look,fixed=(-1,1))
  p.watch(509,(7,29,63,96),gaze=.674,cant=5.4,nod=7.71*laugh)
  p.watch('cove',(52,85,97,131),cant=-4.,gaze=.81)
  p.shrug(-1,2.11*laugh)
  p.say((53.,2.,2.3),(60.,5.81,3.4),(68.,4.6,3.6))
  p.lids(62)
 elif inx==512:
  listen=arc(f,-17,6,51,76);hear=arc(f,42,82,106,143)
  p.weight(11.84*listen-28.13*hear,5.4*listen+1.3*hear,-3.76*listen+5.1*hear,
            fixed=clasp(ease(f,149,124)))
  p.watch(513,(-22,1,41,84),cant=4.1,gaze=.7)
  p.watch(499,(52,81,106,143),cant=-4.73,gaze=.491)
  p.lids(19,66)
 elif inx==513:
  first=arc(f,-17,-5,31,63);second=arc(f,37,74,97,141)
  beat=pulse(f,56.3,4.5)
  p.weight(-7.22*first+38.1*second,4.5*first-2.42*second,3.88*first-4.3*second,free=(-1,1))
  p.clear(-1,4.4,3.2,ease(f,146,104))
  p.clear(1,6.3,7.4,ease(f,149,127)*(1.-second))
  p.watch(512,(-15,-1,24,45),cant=-6.13)
  p.watch(499,(29,57,85,121),cant=3.8,gaze=.74,nod=-6.21*beat)
  p.reach(1,(.324,-.348,.397+.124*beat),second,lift=5.,protract=8.,spin=37.,flex=9.,turn=4.)
  p.say((42.,3.4,2.8),(48.3,3.1,3.3),(54.2,4.7,3.7))
  p.lids(37,108)
def apply(sc):
 company().update(roster)
 for k,config in marks.items():blocking(actor(sc,k).parent,config)
 jobs={k:((1,205),sun) for k in (499,503,504,505,509,510,512,513)}
 cast=Marks(sc,jobs)
 changes={}
 for k,(bounds,fn) in jobs.items():
  p=cast.actors[k]
  changes[k]=len(p.perform(k,bounds,fn))
  p.action.update_tag();p.rig.update_tag()
 sc.frame_set(1);bpy.context.view_layer.update()
 print('Sun deck',len(marks),'changes of stance',changes,flush=True)
 return len(marks),len(jobs)
