"""The third row, and the pair by the foot of the ladder, notice the rider.
The red jersey is the guard. Everyone is kept on their own patch of deck.
"""
import bpy,numpy as np,json
from mathutils import Vector
from onlookers import company,actor
from islanders import Actor,Marks,arc,hips,clasp,pulse,ease,xq,yq,zq,ROOT

class Observers(Marks):
 def __init__(self):
  self.targets={}
  base=ROOT/'geometry'/'perf'
  for names in ('deck','lookout','longpool','featured'):
   with np.load(base/(names+'_touch.npz')) as archive:
    v=archive['p']
   if names=='featured':
    self.targets['slide']=(1,[Vector(pt) for pt in .78*v[1,:,2]+.22*v[1,:,1]])
   else:
    for i,row in enumerate(json.loads((base/(names+'.json')).read_text())['people']):
     k=row['seed']
     if k in (557,558,559,560,575,576,577,578,579,580,581,582,583,584,234,235):
      self.targets[k]=(1,[Vector(pt) for pt in v[i,:,2]])

class Patron(Actor):
 @staticmethod
 def inherits(channel,end):
  # Unlike the opening shots these curves have already passed the glass wall.
  return True

def stage(k,p):
 f=p.frame
 if k==560:
  # Companion at left. A remark and a motion towards the slope. Lead the wrist
  # with the elbow, then drop the hand as the rider catches the curve.
  a=arc(f,655.,671.,686.,701.)
  b=arc(f,678.,699.,722.6,749.)
  c=arc(f,681.,695.,705.,722.)
  d=arc(f,696.4,706.8,713.5,728.7)
  e=arc(f,723.3,730.8,736.,752.)
  p.weight(8.3*a-23.2*b-5.9*c-5.4*e,4.1*a+8.1*b-12.33*e,3.8*a-7.2*b+4.87*e,
           fixed=hips(a+b*.92+e*.33,1,out=.013,front=.012), free=(-1,),elbow_space=.012*b)
  p.clear(-1,9.13,6.4,arc(f,677.,685.,719.,733.))
  p.reach(-1,(.316+.165*d,-.302-.053*d,.248+.075*c-.126*d),
          arc(f,679.4,696.,710.4,728.),pole=(.81,.32,-.946),lift=2.+3.7*c,
          spin=21.7-26.3*d,flex=8.4*c-4.8*d,turn=6.34-10.3*d,protract=7.62)
  p.shrug(1,5.92*e,3.41*e)
  p.watch(559,(652.,669.,681.,696.4),cant=-6.82,nod=2.-6.02*pulse(f,676.,3.9))
  p.watch('slide',(682.,695.,736.,752.),cant=5.8-8.6*e,delay=2.1,nod=1.9-5.2*e)
  p.say((671.7,6.1,3.9),(677.2,4.4,2.58),(684.,8.91,3.96),(691.,4.3,2.84),(732.,5.7,5.4))
  p.lids(665.8,687.5,734.1,squint=.12*b+.26*e)
 elif k==559:
  # A glance over the right shoulder. He is late to see the rider. His arm
  # starts forward while his upper body is still coming back through neutral.
  a=arc(f,653.,675.,685.,706.)
  b=arc(f,689.,707.8,719.,739.2)
  c=arc(f,704.5,721.,727.,740.)
  d=arc(f,726.8,733.,739.7,759.)
  p.weight(-42.3*a+6.31*b+1.48*c-15.8*d,7.14*a+4.25*b+10.11*c-10.2*d,-7.9*a+6.42*b-2.11*c+4.08*d,free=(-1,1))
  p.clear(-1,4.3,5.5,a)
  p.clear(1,6.24,6.61,a+.66*b)
  p.shrug(-1,4.25*a+5.47*d,-3.2*a+1.2*d)
  p.reach(1,(.294-.129*d,-.241-.121*c,.041+.104*c+.212*d),arc(f,696.,717.3,735.,757.),spin=33.6-42.*c,flex=7.31*c,turn=-9.*d,protract=7.64,lift=4.6*c)
  p.watch(560,(655.,673.,688.,704.),cant=-5.8,nod=-3.43+5.87*pulse(f,685.,4.6),gaze=.87)
  p.watch('slide',(689.,705.,738.,757.),cant=-2.85+7.16*d,nod=-4.3*pulse(f,733.2,4.91),delay=3.45)
  p.say((666.,6.51,3.1),(671.2,4.2,2.25),(699.,4.32,3.58),(719.,4.78,4.5),(736.,8.2,3.61),(741.6,5.,3.12))
  p.lids(672.5,695.9,733.25,squint=.087*c+.24*d)
 elif k==558:
  # A steady sweep of the landing zone, then the swimmer beyond.
  a=arc(f,652.,672.,684.7,711.)
  b=arc(f,675.,706.,724.5,744.)
  c=arc(f,704.,726.,735.,751.)
  p.weight(-20.3*a+7.3*b+9.3*c,6.31*a+3.8*b+10.93*c,-4.3*a+4.38*b+3.46*c,
           fixed=hips(a+.87*b+.66*c,1,-1,out=.014,front=.013),elbow_space=.017*c)
  p.watch((15.11,81.42,.12),(651.,670.,684.,706.),cant=-4.1)
  p.watch('slide',(685.,701.,720.,736.),delay=1.78,gaze=.89,nod=1.66)
  p.watch(234,(723.,735.,738.,752.),cant=-3.32,nod=2.31)
  p.lids(677.3,725.6,squint=.112*b+.24*c)
 elif k==557:
  a=arc(f,653.,675.,695.,712.)
  b=arc(f,688.,710.,723.,747.)
  c=arc(f,711.,729.,734.,756.)
  p.body(-13.6*a-25.26*b+7.84*c,4.1*a+5.8*b+7.27*c,-4.01*a+4.81*b-4.6*c)
  p.watch(558,(652.,669.,683.,702.),nod=1.72,cant=4.42)
  p.watch('slide',(687.,707.,733.,755.),delay=4.7,nod=-1.83,cant=-4.11)
  p.say((669.,4.72,3.9),(677.,6.28,3.71))
  p.lids(697.6,732.)
 elif k==556:
  a=arc(f,649.,668.,690.,732.)
  b=arc(f,687.,708.,730.,753.)
  p.body(-23.75*a-29.2*b,5.6*a+9.31*b,6.87*a-4.26*b)
  p.watch('slide',(652.,675.,733.,755.),delay=2.81,cant=-4.31+9.46*b)
  p.lids(670.8,713.2,squint=.19*a)
 elif k==575:
  a=arc(f,651.,680.,698.,725.)
  b=arc(f,672.,697.,714.,747.)
  p.weight(20.67*a+11.68*b,4.9*a+5.7*b,6.26*a+1.82*b,fixed=hips(a,-1),free=(1,))
  p.watch('slide',(646.,667.,725.,749.),cant=-6.4,delay=2.68)
  p.clear(1,13.21,6.7,b)
  p.lids(683.,squint=.135*b)
 elif k==576:
  # Recoil by a few degrees as he goes past.
  a=arc(f,654.,677.,685.,704.5)
  b=arc(f,678.5,693.8,703.,729.6)
  c=arc(f,692.,706.,716.,739.)
  p.body(8.4*a-14.8*b-6.4*c,5.3*a-6.7*b+12.2*c,4.5*a-7.5*b)
  p.watch('slide',(646.,664.,719.,744.),cant=2.16-6.72*b,nod=2.1*a,delay=1.2)
  p.say((682.,9.3,5.99),(693.,4.9,3.8))
  p.lids(685.3)
 elif k==577:
  a=arc(f,659.,676.,691.,715.)
  b=arc(f,676.,699.,713.,741.)
  p.body(-11.83*a+11.97*b,7.3*a+6.93*b,-5.9*a+4.98*b)
  p.watch('slide',(655.,679.,716.,742.),delay=3.281,cant=-6.2+8.56*b)
  p.lids(677.3,714.)
 elif k==578:
  a=arc(f,646.,663.,676.,699.)
  b=arc(f,674.,689.,712.,739.)
  p.weight(-23.68*a+6.14*b,2.44*a+9.42*b,-5.17*a+4.13*b,fixed=hips(a+.65*b,1,-1,out=.014))
  p.watch((10.31,81.2,6.17),(646.,661.,673.,690.),cant=-4.85)
  p.watch('slide',(672.,686.,716.,744.),delay=1.45,nod=1.81,cant=2.37)
  p.lids(679.,715.63)
 elif k==579:
  a=arc(f,650.,671.,683.,708.)
  b=arc(f,676.,699.,712.,744.)
  p.body(7.6*a+12.41*b,3.6*a+4.92*b,2.63*a-3.81*b)
  p.watch('slide',(649.,663.,716.,745.),delay=3.2,cant=-4.1)
  p.say((662.,6.8,2.4),(668.,7.52,2.76),(676.,8.16,4.6))
  p.lids(687.)
 elif k==581:
  a=arc(f,650.,674.,689.,710.)
  b=arc(f,680.,697.,712.,737.)
  p.weight(-12.9*a-32.57*b,6.7*a+8.33*b,-3.8*a-5.72*b,fixed=hips(a+.81*b,1),free=(-1,))
  p.watch(582,(646.,662.,676.,694.),cant=5.4)
  p.watch('slide',(678.,698.,717.,738.),delay=4.53,cant=-3.2)
  p.lids(685.)
 elif k==582:
  a=arc(f,658.,676.,690.,706.)
  b=arc(f,673.,700.,714.,737.)
  p.weight(-29.84*a-22.43*b,4.7*a+12.33*b,-5.72*a+6.4*b,free=(-1,1))
  p.watch(581,(648.,671.,684.,702.),cant=-3.8)
  p.watch('slide',(689.,701.,718.,738.),delay=4.38)
  p.lids(678.,703.)
 elif k==583:
  a=arc(f,649.,675.,697.,722.)
  b=arc(f,681.,703.,717.,738.)
  p.body(-24.22*a-5.2*b,4.4*a+7.29*b,4.71*a-6.94*b)
  p.watch('slide',(654.,672.,715.,738.),delay=3.7,cant=4.7)
  p.lids(682.)
def apply(sc):
 import sunpeople
 company().update(sunpeople.roster)
 cast=Observers()
 result={}
 for k in (556,557,558,559,560,575,576,577,578,579,581,582,583):
  a=Patron(actor(sc,k).parent,cast)
  ch=a.perform(k,(640,766),stage)
  assert len(ch)>6,(k,ch)
  result[k]=len(ch)
 sc.frame_set(1)
 bpy.context.view_layer.update()
 return result
