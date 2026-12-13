"""The seated bather looks past the edge, shakes water off his hand and
raises a knee. The opposite palm carries his weight on the springboard."""
import numpy as np,bpy
from mathutils import Vector
from islanders import arc,ease,pulse,zq,xq,yq,clamp
from signallead import Patron,Observers
from onlookers import actor,company
import downrush

def pose(k,p):
 f=p.frame
 a=arc(f,517.,528.,606.,620.)
 wake=arc(f,520.,538.,550.,568.)
 lean=arc(f,544.,566.,578.,598.)
 turn=arc(f,559.,582.,598.,617.)
 check=arc(f,580.,595.,599.,616.)
 react=arc(f,554.,568.,574.,589.)
 p.body(-4.61*a-13.46*turn+6.17*wake,-12.75*a-6.64*lean+3.97*turn-2.2*check,
        -2.3*lean-4.2*turn+2.96*wake)
 p.watch((16.5,56.4,.12),(519.,536.,546.,559.),cant=-4.7,gaze=.95)
 p.watch((12.21,54.43,.19),(546.,559.,565.,583.),cant=5.72,gaze=.72,nod=-2.3)
 p.watch((20.5,62.36,2.49),(567.,585.,602.,616.),cant=2.7-7.5*check,nod=2.81-6.17*check,gaze=.814)
 p.lids(529.,553.5,577.6,600.,squint=.21*react+.158*wake)
 p.say((547.,5.7,2.6),(552.,7.2,3.21),(560.,4.83,3.08),(587.9,3.82,2.5),(593.7,7.8,3.8),(600.,4.41,2.37))
 # Both hands behind the hip to start. The right one keeps a definite
 # bearing through his change of mind, with the fingers wrapping the edge.
 for s in (-1,1):
  label='Hand.L' if s>0 else 'Hand.R'
  fore='Forearm.L' if s>0 else 'Forearm.R'
  wr=(.2950,.038,-.044)
  p.reach(s,wr,a,pole=(.514,.934,-.529),lift=-13.82,protract=-3.146,spin=-39.,flex=-9.4)
  palm=zq(-s*22.8) @ yq(-s*63.) @ zq(19.23*s) @ p.actor.arms[s][-1]
  p.blend(label,p.absolute(fore).inverted() @ palm,a)
 # A casual one-handed shake to shed the last droplets from the fingers.
 lift=arc(f,535.,553.,584.,607.)
 up=arc(f,541.,557.,561.5,577.)
 flick=arc(f,550.,557.,560.,567.)-arc(f,561.,564.,569.,576.)
 carry=arc(f,534.,544.,595.,603.)
 lower=arc(f,562.,577.,584.,597.)
 p.clear(1,9.2,3.1,carry*(1.-lift))
 p.reach(1,(.325-.17*up+.072*lower,-.274-.103*up+.069*lower,.192+.329*up+.052*flick-.122*lower),lift,
         pole=(1.05,.535,-1.),lift=5.62*up,spin=28.43+24.52*flick+11.7*lower,protract=6.73,flex=-11.2+22.7*flick,turn=-11.89*up+3.9*lower)
 # Periodic kicks disappear into longer and shorter ankle swings.
 heel=arc(f,525.,545.,552.,572.)
 under=arc(f,544.,565.,576.,596.)
 toe=arc(f,569.,587.,594.,607.)
 p.add('Thigh.L',zq(6.1*a+5.96*lean) @ xq(-4.28*heel-8.41*toe))
 p.add('Shin.L',xq(-14.3*heel+17.71*under-16.87*toe))
 p.add('Foot.L',xq(15.62*under-6.76*heel-12.7*toe) @ zq(-4.99*a-2.62*under))
 p.add('Thigh.R',zq(-4.91*a-3.47*wake) @ xq(-2.48*a-3.7*under))
 p.add('Shin.R',xq(5.2*heel-15.21*under+6.43*toe))
 p.add('Foot.R',xq(7.1*heel-9.1*under+3.97*toe) @ zq(6.*under+3.6*heel))
def turn_back(k,p):
 # Lean out to speak over the shoulder of the man seated left. He starts
 # with a small lift of the jaw and turns back when he sees the splash.
 f=p.frame
 word=arc(f,527.,545.,552.,571.)
 point=arc(f,547.,568.,575.,595.)
 duck=arc(f,563.,579.,586.,614.)
 back=arc(f,582.,594.,603.,622.)
 p.weight(-18.82*word-37.12*point-8.6*duck+11.37*back,
           4.1*word+8.9*point+9.4*duck-3.15*back,
           -3.3*word-5.83*point-10.66*duck+5.2*back,free=(-1,1))
 p.clear(-1,5.22,7.21,word+point)
 p.reach(-1,(.224+.208*point,-.281+.114*point,.131+.168*word-.1*duck),
         arc(f,535.,551.,578.,599.),pole=(.85,.27,-.92),spin=11.7+32.6*word,turn=-7.5*point,flex=7.2*word-8.1*point,protract=5.53)
 p.shrug(1,4.7*word+6.5*back,-3.5*word+4.*back)
 p.watch((18.91,56.,2.24),(521.,537.,549.,565.),cant=-3.45,nod=2.21)
 p.watch((22.,58.67,1.98),(548.,564.,581.,601.),cant=3.41-5.6*duck,nod=-5.81*pulse(f,577.4,3.92))
 p.watch((12.6,62.,.3),(582.,598.,605.,622.),cant=-6.23,nod=2.48)
 p.say((538.,5.55,3.4),(543.,7.8,3.2),(548.,4.6,2.73),(564.3,5.82,2.41),(571.,4.38,2.5),(578.2,7.92,3.53))
 p.lids(532.,558.2,587.9,606.,squint=.087*word+.19*duck)

def apply(sc,isolated=False):
 o=actor(sc,445)
 a=Patron(o.parent,Observers())
 ch=a.perform(445,(516,623),pose)
 a.action.update_tag();a.rig.update_tag()
 downrush.reaction(o,445,517,531,609,623)
 if not isolated:
  man=Patron(actor(sc,545).parent,Observers())
  man.perform(545,(518,624),turn_back)
  man.action.update_tag();man.rig.update_tag()
 bpy.context.view_layer.update()
 return len(ch)
