"""The sound on the slide, a hand finding the rail, and a separate conversation."""
import sys
sys.dont_write_bytecode=True
from action import *
from action import (_unit,_norm,_mv,_dot,_q,_rotation,_transpose,_xyz,
                    _x,_y,_z,_path,_ramp,_arc,_pulse,_mix,_basis,_hinge)

def spine(p,rows):
 for j,delay,y,x,z in ((1,0.,.24,.41,.39),(2,.45,.39,.35,.37),(3,1.05,.37,.24,.24)):
  turn_,lean,cant=_path(p.f-delay,rows)
  p.add(j,rot(y*turn_,x*lean,z*cant))

def passive(p,j,rows):
 # Upper-arm swing, elbow flexion and forearm roll about its own long axis.
 sign=1 if j==7 else -1
 yaw,back,wing,fold,spin,drift=_path(p.f,rows)
 s,r=p.pose()
 clav=r[:,j-1];arm=r[:,j]
 a=s[:,j+1]-s[:,j];b=s[:,j+2]-s[:,j+1]
 bendaxis=_unit(np.cross(a,b))
 lift=rot(yaw,back,-sign*wing)
 bend=axisangle(bendaxis,fold)
 roll=axisangle(_unit(b),spin)
 upper=lift@arm
 lower=lift@bend@roll@r[:,j+1]
 p.set(j,_transpose(clav)@upper)
 p.set(j+1,_transpose(upper)@lower)
 if j==7 or p.k==601:
  # Extension is measured in the moving palm frame.
  h=p.hands[j+2]
  p.add(j+2,axisangle(np.broadcast_to(h.U[:,1],(len(p.f),3)),-2.65*drift),local=True)

def plank(p):
 f=p.f
 # The feet stay planted while the pelvis moves onto the right heel.
 p.feet([
  (145,0,0,0,0,0),(157,4,-1,-1,.6,-.2),(169,-2,3,-2,-1.,.1),
  (181,-9,2,-3,-2.8,.9),(191,-16,6,-4.5,-5.1,1.4),
  (195,-15,4,-4,-4.9,1.1),(200,-5,-9,-11,-3.9,.6),
  (204,-2,-10,-7,-2.7,-.3),(211,1,-1,-1,-.4,-.2),(214,0,0,0,0,0)])
 spine(p,[
  (145,0,0,0),(155,1.3,-.7,-.4),(163,.4,.14,.47),
  (170,-1.9,.65,1.2),(178,-5.6,1.1,1.3),(182,-10.7,.2,.3),
  (189,-22.,-1.5,-1.6),(193,-23.,-1.7,-2.3),(196,-22.7,-.9,-1.6),
  (200,-16.2,6.5,2.8),(203,-10.6,5.7,3.7),
  (208,-4.4,1.4,.1),(212.8,0,0,0)])
 # Protraction and elevation of the two collarbones are independent.
 stretch,rise,pull,lift=_path(f,[
  (145,0,0,0,0),(152,.6,.24,-1.,-.7),(162,1.,-.2,-.8,-.35),
  (169,2.9,.6,1.5,-.65),(177,6.3,2.4,2.3,-1.1),
  (183,8.5,-2.,3.8,-1.7),(190,8.,-3.1,6.3,-2.5),
  (196,7.3,-2.7,7.2,-1.3),(199.6,5.5,.65,-2.9,7.5),
  (202,3.6,2.,-3.1,6.7),(206,1.,1.2,-1.3,1.6),
  (210,-.6,-.5,1.,-.6),(214,0,0,0,0)])
 p.add(6,_z(-stretch)@_y(-rise));p.add(13,_z(-pull)@_y(lift))
 # A second, quicker sound draws her around. The eyes are already
 # searching right in the original shot, before the head overtakes them.
 for j,w,delay in ((4,.44,0.),(5,.56,-.4)):
  h,n,b=_path(f-delay,[
   (146,0,0,0),(157,-1.,-.5,1.1),(166,.3,1.2,-.9),
   (175,1.5,1.4,-.8),(179,.3,.55,-.7),(183,-13.9,-4.5,-3.4),
   (187.6,-28.6,-6.,-4.8),(191,-27.7,-5.4,-5.4),
   (195,-24.8,-2.2,-3.9),(197,-23.5,-1.9,-2.5),
   (200.8,-11.1,9.2,5.1),(204,-6.,4.,4.2),(209,-2.,-1.3,1.1),(214,0,0,0)])
  p.add(j,rot(h*w,n*w,b*w))
 for j in (23,24):
  yaw,pitch=_path(f,[
   (145,0,0),(163,0,0),(176,0,0),(178.75,-2.5,-6.8),
   (184,-1.5,-1.4),(188,-2.,2.8),(191,-3.,5.4),(196,-5.6,4.9),
   (199.2,3.1,-1.8),(202.8,2.2,-4.3),(208,-1.7,1.8),(214,0,0)])
  p.add(j,_z(yaw)@_x(pitch))
 squeeze=_path(f,[(195,0.),(197,.11),(198.7,1.),(199.9,.995),(201.4,.49),(203,.17),(207.,0.)])[0]
 for j,closed in ((21,24.7),(22,-8.9)):
  p.add(j,_x(closed*squeeze))
 # Relaxed hand swings outward from the skirt as the shoulder goes back.
 passive(p,14,[
  (145,0,0,0,0,0,0),(149.5,-.4,.8,8.45,1.5,-1.9,4.9),
  (155,-1.7,1.3,7.8,1.9,-.6,5.6),(164,1.2,-.3,6.8,2.,1.2,5.5),
  (176,-.4,-1.5,5.4,3.6,-4.2,6.4),(184,3.,-.8,6.9,6.1,-7.5,6.1),
  (191,5.8,4.4,6.,7.3,-6.3,5.9),(196,7.3,3.8,5.95,7.9,-3.8,5.6),
  (198.5,6.6,6.1,5.6,7.1,-4.8,6.7),(201.9,3.,-.6,13.4,13.8,6.1,1.),(204.5,-.6,.3,14.4,15.4,3.8,2.2),
  (210,-1.7,1.7,9.2,4.8,-2.3,5.4),(214,0,0,0,0,0,0)])
 passive(p,7,[
  (145,0,0,0,0,0,0),(149.65,1.9,-.7,6.2,1.3,2.1,-4.3),
  (157,1.4,.8,5.5,2.3,1.2,-5.),(163,-.5,1.,5.55,3.6,-2.1,-5.5),
  (170,-1.2,-.7,8.2,7.2,-9.,-4.6),(179,-2.,-1.7,9.7,12.,-14.,-2.8),
  (195,-2.,-1.7,9.7,12.,-14.,-2.8),(205,-.4,-1.9,9.8,7.,-8.,-4.3),
  (210.4,1.,.4,8.2,3.,-.5,-4.9),(214,0,0,0,0,0,0)])
 brace(p)

def brace(p):
 # Approach from above, catch the rail, then open and lift clear of it.
 f=p.f
 wrist,M=p.rpose()
 left=_arc(f,162.,174.5,205.5,211.)
 orient=_arc(f,162.8,178.,202.,211.)
 settle=_arc(f,164.,176.,204.,210.)
 x,y,z,t=_path(f,[
  (162,69,182,-44,19),(169,68,128,35,21),
  (174,36,52,68,24),(177,14,15,49,25),
  (179,5,4,23,24),(182,0,0,0,22),
  (186,0,0,0,23),(192,0,0,0,25),
  (196,0,0,0,24),(200,0,0,0,26),(201.45,5,1,14,30),
  (203.4,19,18,57,29),(204.8,33,65,60,26),(206.35,49,115,31,24),(210,68,158,-17,17),(211,68,166,-31,16)])
 target=wrist+_xyz(x,y,z)*.001
 s,r=p.world()
 shoulder,elbow,origin=np.moveaxis(s[:,7:10],1,0)
 a,b=elbow-shoulder,origin-elbow
 end=origin+left[:,None]*(target-origin)
 natural=_unit(a-_unit(a+b)*_dot(_unit(a+b),a)[:,None])
 pole=_mv(_z(-t),np.array([0.,1.,0.]))
 pole=_unit(natural+settle[:,None]*(pole-natural))
 arm,lower=_hinge(*p.lengths[7:9],end-shoulder,pole)
 top=_basis(arm,lower)@_transpose(_basis(a,b))@r[:,7]
 far=_basis(lower,-arm)@_transpose(_basis(b,-a))@r[:,8]
 trail=far@_transpose(r[:,8])@r[:,9]
 pronation=turn(lower,M@_transpose(trail))
 final=axisangle(_unit(lower),pronation*orient*.965)@far
 hand=blend(trail,M,orient)
 p.set(7,_transpose(r[:,6])@top)
 p.set(8,_transpose(top)@final)
 p.set(9,_transpose(final)@hand)
 p.audit.update(wrist=end,arm=arm,forearm=lower,pronation=pronation)

def summary(p,interval=3):
 s,r=p.world()
 i=np.arange(0,len(p.f),interval*8)
 head=euler(r[:,5]);neck=euler(_transpose(r[:,3])@r[:,5]);ctr=euler(r[:,3])
 deg=np.rad2deg(Rotation.from_matrix(_rotation(p.q[:,9])).magnitude())
 elbow=sweep(s[:,8]-s[:,7],s[:,9]-s[:,8])
 prev=p.audit.get('pronation',np.zeros_like(deg))
 for a in i:
  print('%5.1f H '%p.f[a],head[a].round(1),'C',ctr[a].round(1),'N',neck[a].round(1),'wrist',s[a,9].round(3),'bend %3d dev %3d roll %3d'%(elbow[a],deg[a],prev[a]))
 speeds=_norm(np.diff(s,axis=0))*(24./np.diff(p.f)[:,None])
 changes=2.*np.rad2deg(np.arccos(np.abs(_dot(_unit(p.q[1:]),_unit(p.q[:-1]))).clip(max=1.)))/np.diff(p.f)[:,None]
 print('Angular speed, deg/frame',changes.max(0).round(2),'at',p.f[changes.argmax(0)])
 print('Linear speed, m/s',speeds.max(0).round(2),'at',p.f[speeds.argmax(0)])
 print('Edge delta',np.max(abs(p.delta()[[0,-1]]),axis=(0,2)))
 if p.k==601:
  print('Foot motion mm',_norm(s[:,[12,19]]-p.world(True)[0][:,[12,19]]).max()*1.e3)
  assert np.max(abs(s[:,9]-p.audit['wrist']))<1.e-5

if __name__=='__main__':
 p=Player(601);plank(p)
 summary(p,2)

def steps(p):
 # The listener is at three quarters to his left. He draws a small shape
 # on the near beat, then turns the palm out to count off the next point.
 f=p.f
 spine(p,[
  (145,0,0,0),(147.5,-.9,.85,-.7),(152.2,1.7,-.55,.16),
  (154.5,2.,-1.2,1.7),(159.2,-1.85,1.6,-1.3),(163.,-1.35,1.,-1.1),
  (169.,.84,-1.,1.35),(175.,1.7,-.8,1.6),(182.,-.2,.29,-.4),(191.,0,0,0)])
 for j,gain in ((4,.42),(5,.58)):
  yaw,lean,cant=_path(f,[
   (145,0,0,0),(148,.85,.7,.9),(151,-1.2,1.6,-.1),(155,-1.6,-.53,-1.7),
   (159.,1.5,.7,1.3),(163.,1.1,-.4,.8),(171.,-1.4,.7,-1.4),
   (177.,-.6,.25,-.6),(183.,.5,-.1,.14),(191.,0,0,0)])
  p.add(j,rot(yaw*gain,lean*gain,cant*gain))
 passive(p,14,[
  (145,0,0,0,0,0,0),(149.,.2,.6,.7,.5,-3.1,0),
  (154.,-1.7,1.8,1.9,2.3,-8.5,0),(161.,.4,-1.1,.55,3.2,2.,0),
  (166.,1.3,.5,.9,1.5,3.,0),(174.,.3,1.2,1.3,.47,-.8,0),
  (182.,-.6,-.6,.5,.7,.7,0),(191.,0,0,0,0,0,0)])
 # Targets in the actor's own axes, millimetres. A little elbow
 # abduction on the second beat leaves space for the wrist to supinate.
 x,y,z,i,j,k,roll,h,v,d=_path(f,[
  (145,0,0,0,0,0,0,0,0,0,0),
  (147.9,-3,-8,13,6,-1,0,6,-1,1,2),
  (152.7,-24,25,9,-7,10,-2,-13,2,-7,-9),
  (154.,-27,22,13,-7,8,-2,-17,4,-6,-9),
  (158.5,-8,-37,43,12,-6,3,-39,4,9,-3),
  (161.,1,-37,35,15,-7,3,-36,2,7,3),
  (164.2,14,-24,13,13,-3,1,-16,-2,2,2),
  (168.5,15,-17,-24,8,6,-1,3,-4,-8,-4),
  (173.,4,-6,-37,4,7,0,9,-3,-5,-3),
  (180.,-7,2,-17,-3,2,0,3,1,1,1),
  (190.,0,0,0,0,0,0,0,0,0,0)])
 s,r=p.pose()
 shoulder=s[:,7]
 tip=p.oldp[:,9]+_xyz(x,y,z)*.001
 a=p.oldp[:,8]-p.oldp[:,7];b=p.oldp[:,9]-p.oldp[:,8]
 pole=p.oldp[:,8]-shoulder+_xyz(i,j,k)*.001
 arm,low=_hinge(*p.lengths[7:9],tip-shoulder,pole)
 top=_basis(arm,low)@_transpose(_basis(a,b))@p.oldr[:,7]
 far=_basis(low,-arm)@_transpose(_basis(b,-a))@p.oldr[:,8]
 fore=axisangle(_unit(low),roll*.86)@far
 hand=rot(h,v,d)@axisangle(_unit(low),roll)@far@_transpose(p.oldr[:,8])@p.oldr[:,9]
 p.set(7,_transpose(r[:,6])@top)
 p.set(8,_transpose(top)@fore)
 p.set(9,_transpose(fore)@hand)
 p.audit.update(wrist=tip,arm=arm,forearm=low,pronation=roll)
