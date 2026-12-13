"""Break-up downstream of the three slides. Reuse actual FLIP ejection
points and velocities. A tearing film releases many tiny drops together.
Keep their neighbours as they travel for temporal consistency.
"""
from pathlib import Path
import bpy
import numpy as np
from spindrift import (_flight,_read,_write,_attr,_smooth,GLINT,CLOUD,VELOCITY,PARCEL,AGE,ROOT,WET)
NAMES=('north','warm','three','four')
def glints():
 # Same moving refractive drops as the submerged dive. Apply throughout
 # each complete event, without the early roll dissolve.
 src=bpy.data.node_groups.get('Spindrift • entry and recovery')
 assert src is not None
 group=src.copy()
 group.name='Spindrift • at the lip'
 r=next(node for node in group.nodes if node.label=='Return to the original spray')
 r.inputs[1].default_value=1450.
 r.inputs[2].default_value=1444.
 r.label='Refracting drops during the ride'
 return group
def distribution(sp,seed):
 # Choose a broken fan of ligaments, narrower for the outer, fast drops.
 # This field is sampled once at the instant of release, never in world space.
 rng=np.random.default_rng(seed)
 x,y,z,u,v,w,r,t,drag=sp.T
 t=t-t.min()
 dx=x-1.92*t
 a=np.sin(8.1*dx+10.6*y+3.1*z+.57*u-1.3*v+3.1*t+seed%71)
 b=np.sin(17.1*y-3.1*dx+5.4*z-1.68*u+1.75*w-8.03*t)
 c=np.cos(26.58*dx-13.2*z+1.31*v+6.32*y+17.55*t+2.251*a)
 d=np.sin(8.31*z+2.11*w+3.49*v+13.17*t-2.604*c)
 concert=.583*a+.413*b+.334*c+.182*d
 thick=.237+.806*_smooth(concert,-.452,.636)
 wet=.147+.973*rng.power(2.63,len(sp))
 bundled=.156+.963*thick*wet
 # Freshly released water is mostly optically dense close to the crest.
 ref=.0021*np.maximum(r/.00221,.01)**.71
 count=ref*bundled
 count=np.minimum(.00536,count*rng.uniform(.762,1.425,len(sp)))
 scatter=1.-_smooth(np.abs(y),.11,1.32)*_smooth(np.abs(v),1.41,4.5)*.329
 fall=rng.uniform(.053,.492,len(sp))*(1.29-.386*thick)
 return count*scatter,fall
def cloud(event,sp,group,seed):
 new,loss=distribution(sp,seed)
 tally=np.float64([0.,0.,0.,0.])
 for frame,o in sorted(event):
  me=o.data
  assert me.users==1 and not me.attributes.get(PARCEL),o.name
  p=_read(me.vertices)
  u=(_read(me.shape_keys.key_blocks['Flow'].data)-p)*24.
  r=_read(me.attributes['bead'].data,'value',1).ravel()
  rows,t=_flight(sp,frame)
  a=len(rows)
  if a:
   tail=min(1.,r[0]/sp[rows[0],6])
   assert np.max(np.abs(sp[rows,6]*tail-r[:a]))<2.e-6,o.name
   estimate=sp[rows,:2]+sp[rows,3:5]*(1-np.exp(-sp[rows,8,None]*((frame-1)/24.-sp[rows,7,None])))/sp[rows,8,None]
   assert np.max(np.abs(estimate-p[:a,:2]))<3.e-5,o.name
   area=(r[:a]**2).sum()
   decay=_smooth(-u[:a,2],.381,1.878)*_smooth(t,.113,.347)
   erode=1.-loss[rows]*decay
   r[:a]=tail*new[rows]*erode
   assert r.min()>=0
   tally+=np.float64([a,len(p)-a,area,(r[:a]**2).sum()])
  # Avoid reading the Monte Carlo subsurface samples as dense white foam.
  # Each bubble carries the reciprocal of water's index of refraction.
  r[a:]*=.785
  u[a:]*=.117
  u[a:,2]+=.519
  ti=np.full(len(p),-1.,dtype='f')
  ti[:a]=t
  ids=np.ones(len(p),dtype='i')
  ids[:a]=rows+seed
  _write(me.attributes['bead'].data,r,'value')
  _attr(me,VELOCITY,u,'FLOAT_VECTOR')
  _attr(me,AGE,ti)
  _attr(me,PARCEL,ids,'INT')
  me.update()
  o.modifiers[0].node_group=group
 return int(tally[0]),int(tally[1]),round(float(tally[3]/tally[2]),4)
def films(rows):
 # The thin edge of the crest transmits more light than the compressed
 # centre. Against the flow, stretch patches of lower aeration out into
 # streaks that persist as the hairpin rolls over.
 for frame,o in rows:
  me=o.data
  p=_read(me.vertices);u=(_read(me.shape_keys.key_blocks['Flow'].data)-p)*24.
  x,y,z=p.T
  a,b,c=u.T
  foam=_read(me.attributes['entrained'].data,'value',1).ravel()
  occ=_read(me.attributes['skimming'].data,'value',1).ravel()
  v=frame/24.
  # Evaluate 6–12 cm behind a moving face.
  x0=x-.064*a
  y0=y-.085*b
  z0=z-.062*c
  turn=np.sin(4.85*x0-8.69*v+7.431*y0-2.917*z0)
  grad=np.sin(19.81*y0+9.55*z0+5.14*x0-10.82*v+1.7*turn)
  fine=np.sin(28.47*x0-14.13*z0-16.27*y0+2.34*grad-24.896*v)
  thin=_smooth(z,.006,.273)
  high=_smooth(z,.429,1.417)
  flow=_smooth(.637*turn+.514*grad+.341*fine,-.556,.581)
  dense=_smooth(foam,.416,.97)
  air=(.866-.272*thin-.123*high+.285*dense+.144*flow)
  tr=1.-thin*(1.-flow)*(.21+.177*high)*(1.-.526*dense)
  foam=np.clip(foam*air,0.,1.)
  occ=np.clip(occ*tr,0.,1.)
  _write(me.attributes['entrained'].data,foam,'value')
  _write(me.attributes['skimming'].data,occ,'value')
  me.update()
 return len(rows)
def apply(sc,names=NAMES):
 group=glints()
 tally={}
 for i,key in enumerate(names):
  source=('detail_' if key in ('north','warm') else 'wave_')+key
  sp=np.load(ROOT/source/'spray.npy')
  def members(mark):
   return [(int(o.name.split()[-1]),o) for o in sc.objects if o.name.startswith(mark+key+'   ')]
  drops=members(CLOUD)
  sheets=members('Sheet • ')
  assert len(drops)>8 and len(sheets)>8,key
  tally[key]=len(drops),films(sheets),cloud(drops,sp,group,5779+279*i)
 print('Breaking droplets',tally,flush=True)
 return tally
