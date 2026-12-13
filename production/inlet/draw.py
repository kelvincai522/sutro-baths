"""Small test scene, with the same bank and rigs as the production file."""
import bpy,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import shallows,landings,ebb
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
with bpy.data.libraries.load(str(root/'scene'/'WEIR.blend'),link=False) as (a,b):
 b.objects=[n for n in a.objects if n.startswith(('slow  ·  ','breast  ·  ','Treading water  ·  ','overarm  ·  ')) or n==shallows.WATER]
for o in b.objects:
 sc.collection.objects.link(o)
 if o.parent and o.parent.name not in sc.objects:sc.collection.objects.link(o.parent)
print('Objects',len(b.objects),flush=True)
me=sc.objects[shallows.WATER].data
buf=np.empty((len(me.vertices),3),'f')
me.vertices.foreach_get('co',buf.ravel())
lookup=np.empty(len(buf),'i');bank=np.empty_like(buf)
me.attributes[shallows.LOOKUP].data.foreach_get('value',lookup)
me.attributes[shallows.BANK].data.foreach_get('vector',bank.ravel())
x,y=landings._grid(buf)
print('Capacity',buf.shape,'grid',len(x),len(y),'pitch',np.diff(x[:2]),np.diff(y[:2]),'active',np.sum(lookup>0),'fine',np.sum(lookup<0),flush=True)
r=lookup[lookup>0]
print('Range',r.min(),r.max(),'sites',len(r),'headers',np.sum(bank[r,2]-bank[r,1]+1),'bytes',bank.size,flush=True)
before=shallows.tracks(sc)
print('Timing',before[288].shape)
for k,v in before.items():
 if min(np.linalg.norm(v[:135,1,:2]-before[t][:135,1,:2],axis=1).min() for t in (288,293,294))<6:print('Near',k,v[0,1])
print(ebb.apply(sc),flush=True)
after=shallows.tracks(sc)
if 'save' in sys.argv:
 np.savez(root/'inlet/quiet.npz',v=buf,lookup=lookup,bank=bank,**{'b%d'%k:v for k,v in before.items()},**{'a%d'%k:v for k,v in after.items()})
if 'sculls' in sys.argv:
 import inlet.sculls as dives
 print('Repair',dives.apply(sc,before),flush=True)
 print('Verify',dives.verify(sc),flush=True)
