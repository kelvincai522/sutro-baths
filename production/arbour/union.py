"""Check the second conversation in motion, across a save and reopen."""
from pathlib import Path
import atexit,bpy,bmesh,json,sys,numpy as np
sys.path.insert(0,str(Path.cwd()))
import encounter,bristles,fibreline,leafage
from humidity import _points
from upstairs import DETAIL
args=sys.argv[sys.argv.index('--')+1:]
addons=[__import__(v) for v in args[0].split(',')] if args else [encounter,leafage,bristles,fibreline]
s=bpy.context.scene;s.frame_set(976)
people=[137,138,141,142]
actors=[encounter.SS[str(k)]['name'] for k in people]
palm_names=[o.name for o in leafage.plants(s)]
labels=actors+['North gallery • dress details '+str(k) for k in people]+[DETAIL+str(k) for k in people]+palm_names
edge=[1.,847.,847.83,848.25,1151.875,1153.,1440.]
def get(f,names):
 s.frame_set(int(f),subframe=f-int(f))
 dep=bpy.context.evaluated_depsgraph_get()
 def read(tag):
  if s.objects[tag].hide_render and s.objects[tag].hide_viewport:return np.zeros((1,3))
  src=s.objects[tag].evaluated_get(dep)
  mt=np.asarray(src.matrix_world)
  return np.float32(_points(src.data)@mt[:3,:3].T+mt[:3,3])
 return {n:read(n) for n in names}
def compare(baseline,extend=False):
 worst=0.
 for f,state in baseline.items():
  view=get(f,list(state))
  for name,expected in state.items():
   v=view[name]
   if len(expected)<len(v) and extend:
    v=v[:len(expected)]
   err=float(abs(expected-v).max())
   if err>.000015: print('excess',f,name,err,flush=True)
   worst=max(worst,err)
 assert worst<.00004
 print('Compared',len(baseline),'samples, largest difference, micrometres',1e6*worst,flush=True)
baseline={f:get(f,labels) for f in edge}
s.frame_set(976)
for m in addons:print('Making',m.__name__,m.apply(s),flush=True)
for m in addons:print('Verifying',m.__name__,m.verify(s),flush=True)
compare(baseline,True)
retain={f:get(f,labels) for f in [882.653,941.,960.,970.5,982.,990.75,1003.,1019.,1033.5]}
s.frame_set(976)
tmp=Path('arbour/union-check.blend').resolve()
bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=False,check_existing=False)
bpy.ops.wm.open_mainfile(filepath=str(tmp))
s=bpy.context.scene
for m in addons:print('Reloaded',m.__name__,m.verify(s),flush=True)
compare(baseline,True)
compare(retain)
binding=dict(np.load('arbour/roots.npz'))
n=1582
e=4182
R=binding['surface'][:n]
W=binding['weight'][:n]
A=actors[-1];B=DETAIL+'142'
steps=np.arange(918.,1049.,.5);measures=[];most=0
for f in steps:
 state=get(f,[A,B])
 skin=(state[A][R]*W[:,:,None]).sum(1)
 roots=state[B][e:e+30*n].reshape(n,10,3,3)[:,0,:,:].mean(1)
 distance=np.linalg.norm(roots-skin,axis=-1)*1000.
 highest=np.quantile(distance,[0.,.5,.998,1.])
 measures.append(highest)
 if f in (918.,960.,976.,991.,1010.):print(f,'shaft roots to skin, mm',np.round(highest,4),flush=True)
 if highest[-1]>.205 and not most:
  most=1;print('Check',int(f),int(distance.argmax()),roots[distance.argmax()],skin[distance.argmax()])
m=np.array(measures)
print('min and max',m.min(0),m.max(0))
assert np.max(m)<.205 and np.min(m)>.096
print('Bound',n*len(steps),'separate sample locations on animated upper lip.')
tmp.unlink(missing_ok=True)
