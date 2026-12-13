"""Separate coastal flights. Native keys include the shutter at each end of the shot."""
from outcrop import *
import wing
from flights import flight,flock

def glide(v,active,d,bank):
 # One side cups the relative wind while the other holds its span.
 basis=wing.reshape(v,active,glide=d)
 out=basis.copy()
 u=np.clip((abs(basis[active,0])-.16)/.53,0.,1.)
 sign=np.sign(basis[active,0])
 out[active,2]+=np.float32(.073*bank*sign*u*u)
 out[active,1]+=np.float32(.024*bank*sign*u)
 out[active,0]-=np.float32(.021*bank*u*u)
 return out
LIFT='10   Flight lines'
def build():
 # The nearer bird rests its wings on the updraft from the sea wall.
 # A second bird passes farther back, still gaining height.
 a,b,c,_=flock[0]
 flock[0]=(a,b,c,[(1.29,2.29),(3.448,4.214),(4.913,5.724),(6.59,7.82),(10.56,11.492)])
 a,b,c,_=flock[1]
 flock[1]=(a,b,c,[(.367,1.872),(3.158,4.451),(6.734,8.11),(11.682,13.)])
 pal=wing.plumage()
 for i,(scale,phi,rate,phrases) in enumerate(flock):
  b=B('Western gull • '+('the rock' if i<2 else 'the incoming wave')+' %02d'%(i+1),LIFT)
  wing.hull(b,pal)
  a=len(b.verts)
  for s in [-1,1]:wing.flight_feathers(b,pal,s)
  v=np.float32(b.verts);active=slice(a,len(v))
  b.verts=wing.reshape(v,active).tolist()
  o=b.finish();o.scale=(scale,)*3;o.rotation_mode='XYZ'
  frames=np.arange(-1.,291.01,.25)
  xyz,angles,air,theta,flap=flight(i,frames)
  animate(o,'location',frames,xyz)
  animate(o,'rotation_euler',frames,angles)
  o.shape_key_add(name='Full extension')
  keys=o.data.shape_keys
  def shotkey(name,geo,value):
   key=o.shape_key_add(name=name,from_mix=False)
   key.data.foreach_set('co',np.ascontiguousarray(geo,dtype='f').ravel())
   animate(keys,key.path_from_id('value'),frames,value)
  t=(frames-1.)/24.
  jitter=np.sin(t*2.923+.759*phi)*np.cos(t*1.361+phi)
  for j,d in enumerate([-1,1]):
   shotkey(('Downward flex','Upward flex')[j],wing.reshape(v,active,glide=d),(1.-flap)*np.clip(jitter*d,0.,1.))
  roll=np.clip(-1.31*angles[:,1]+.164*np.cos(t*3.21+phi),-1.,1.)
  for j,d in enumerate([-1,1]):
   shotkey(('Starboard primaries','Port primaries')[j],glide(v,active,0.,d),(1.-flap)*np.clip(roll*d,0.,1.))
  steps=36
  u=theta*steps/TAU
  for j in range(steps):
   val=flap*np.clip(1.-np.abs((u-j+steps*.5)%steps-steps*.5),0.,1.)
   shotkey('Stroke %02d'%(j+1),wing.reshape(v,active,TAU*j/steps),val)
  o.cycles.use_deform_motion=True
  o.cycles.motion_steps=3
  o['Wingspan (m)']=round(scale*1.392,3)
  o['Stroke cycle (Hz)']=rate
  o['About the flight']='Each body banks into its turn and heads slightly across the breeze. Remiges, wing and wrist have different phase and flex during recovery.'
  log(f'Coast • gull {i+1}, {len(v)} points, {air.min():.2f} to {air.max():.2f} m/s')
