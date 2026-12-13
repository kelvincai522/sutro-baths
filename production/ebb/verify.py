import numpy as np
from toboggan import _rows,_BONES
def mesh(body):
 v=xyz(body)
 me=body.data
 t=np.empty((len(me.polygons),3),'i')
 me.polygons.foreach_get('vertices',t.ravel())
 m=np.empty(len(t),'i')
 me.polygons.foreach_get('material_index',m)
 w=np.zeros((len(me.vertices),len(_BONES)),np.float32)
 which=[_BONES.index(g.name) if g.name in _BONES else -1 for g in body.vertex_groups]
 for i,vtx in enumerate(me.vertices):
  for g in vtx.groups:
   k=which[g.group]
   if k>=0:w[i,k]=g.weight
 print('Weights',w.sum(1).min(),w.sum(1).max(),np.bincount(w.argmax(1)))
 return dict(V=v,T=t,M=m,W=w)
def extract_source(n,body):
 rig=body.parent
 pb,paths,rest,sk,action=bones(rig)
 o=dict(sk=sk,rest=rest,names=np.array(_BONES),**mesh(body))
 groups={}
 for c in action.fcurves:
  groups.setdefault(c.data_path,[]).append(c)
 for j,k in enumerate([*paths,'location','rotation_quaternion']):
  default=pb[j].rotation_quaternion if j<len(paths) else (rig.location if j==25 else rig.rotation_quaternion)
  curves=sorted(groups.get(k,[]),key=lambda c:c.array_index)
  for i,val in enumerate(default):
   c=next((x for x in curves if x.array_index==i),None)
   o[f'curve_{j}_{i}']=_rows(c) if c else np.array([[1.,float(val)]])
  v=o[f'curve_{j}_0'][:,0]
  b=v[(v>=1.)&(v<=165.)]
  print('Live',j,k,len(curves),len(b),b[:2],b[-2:],flush=True)
 stamp('Curves')
 f=np.arange(.5,162.01,.25)
 o['cameraF']=f
 o['camera']=np.zeros((len(f),4,4),dtype=float)
 o['lens']=np.zeros(len(f),dtype=float)
 for k,t in enumerate(f):
  dg=take(t)
  o['camera'][k]=np.asarray(cam.matrix_world)
  o['lens'][k]=cam.data.lens
  if t in (.5,1.,6.,12.,21.,34.,42.,47.,53.,61.,77.,84.,95.,105.,111.,134.,161.,162.):
   o['pre'+str(t)]=xyz(body,dg,True)
   o['prej'+str(t)]=np.array([rig.matrix_world @ pose.head for pose in pb])
 stamp(n,'source')
 np.savez(TMP/f'{n}.npz',**o)
def run(ctx):
 globals().update(ctx)
 if mode=='audit':
  import native_ebb
  return native_ebb.run(ctx)
 if mode=='source':
  for n,o in zip(ACTORS,cast):extract_source(n,o)
 else:
  import measure
  measure.run(ctx)
