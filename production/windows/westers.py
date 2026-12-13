"""Separate coastal flights. Native keys include the shutter at each end of the shot."""
from outcrop import *
import wing
from flights import flight,flock
LIFT='10   Flight lines'
def build():
 pal=wing.plumage()
 for i,(scale,phi,rate,phrases) in enumerate(flock):
  b=B('Western gull • '+('the rock' if i<2 else 'the incoming wave')+' %02d'%(i+1),LIFT)
  wing.hull(b,pal)
  a=len(b.verts)
  for s in [-1,1]:wing.flight_feathers(b,pal,s)
  v=np.float32(b.verts);active=slice(a,len(v))
  b.verts=wing.reshape(v,active).tolist()
  o=b.finish();o.scale=(scale,)*3;o.rotation_mode='XYZ'
  frames=np.arange(-1.,291.01,.5)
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
  steps=20
  u=theta*steps/TAU
  for j in range(steps):
   val=flap*np.clip(1.-np.abs((u-j+steps*.5)%steps-steps*.5),0.,1.)
   shotkey('Stroke %02d'%(j+1),wing.reshape(v,active,TAU*j/steps),val)
  o['Wingspan (m)']=round(scale*1.392,3)
  o['Stroke cycle (Hz)']=rate
  o['About the flight']='Each body banks into its turn and heads slightly across the breeze. Remiges, wing and wrist have different phase and flex during recovery.'
  log(f'Coast • gull {i+1}, {len(v)} points, {air.min():.2f} to {air.max():.2f} m/s')
