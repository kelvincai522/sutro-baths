"""Earlobe settings on the three women and the motion of two pendant pairs."""
from pathlib import Path
import bpy,numpy as np
from countenance import P
from wetwool import fill
from finishes import node,connect,vec
from splash import start_nodes,output,named
TRIAL=Path(__file__).resolve().parent/'arbour'/'support.npz'
NAME='Drops • the weight of the setting'
LABEL='North gallery • dress details '
PEOPLE=(137,138,141)
def channels(n,y,name,t,q):
 xyz=node(n,'ShaderNodeCombineXYZ',-1194,y)
 xyz.label=name
 for j in range(3):
  inp=xyz.inputs[j]
  inp.default_value=0.
  inp.keyframe_insert('default_value',frame=1.,group=name)
  c=n.animation_data.action.fcurves.find(inp.path_from_id('default_value'))
  c.keyframe_points.add(len(t)+1)
  xy=np.empty((len(t)+2,2),'f')
  xy[0]=1.,0.;xy[-1]=1440.,0.;xy[1:-1,0]=t;xy[1:-1,1]=q[:,j]
  c.keyframe_points.foreach_set('co',xy.ravel())
  for z in c.keyframe_points:z.interpolation='LINEAR'
  c.update()
 return xyz.outputs[0]
def pin(o,k,d):
 key=str(k)
 n,g=start_nodes(NAME+' '+key)
 a=np.load(P/('silver'+key+'.npz'))
 mats=list(a['mats']);p=a['v'];f=a['f'];mi=a['mi']
 assert len(p)==len(o.data.vertices)
 def mat(name):
  idx=np.unique(f[mi==mats.index(name)])
  return idx[p[idx,2]>.57]
 hasdrop=k!=137
 setting=mat('stud')
 jewel=mat('pearl' if k==138 else 'garnet')
 sets=np.union1d(setting,jewel)
 if hasdrop:sets=np.union1d(sets,mat('gold'))
 assert len(setting)==192 and len(sets)==(646 if hasdrop else 384),(k,len(setting),len(sets))
 result=None
 times=d['frames']
 for i,sign in enumerate((-1,1)):
  side='Near' if i==0 else 'Far'
  stud=setting[p[setting,0]*sign>0]
  pos=p[stud].astype(float).mean(0)
  members=sets[p[sets,0]*sign>0]
  for j,label in enumerate(['set','hang'] if hasdrop else ['set']):
   channel=side+(' setting' if j==0 else ' pendant')
   a0=np.zeros(len(p),'f')
   if not j:a0[members]=1.
   else:
    metal=mat('gold')
    metal=metal[p[metal,0]*sign>0]
    a0[metal]=np.clip((pos[2]-p[metal,2])/.0144,0.,1.)
    drop=jewel[(p[jewel,0]*sign>0)&(p[jewel,2]<pos[2]-.007)]
    assert len(drop)==96
    a0[drop]=1.
   fill(o,channel,a0)
   m=i*2+j
   y=406-439*m
   v=channels(n,y,channel,times,d[label+key][:,i])
   scale=named(n,channel,-1197,y-191)
   move=vec(n,'SCALE',v,scale,-957,y-47)
   result=move if result is None else vec(n,'ADD',result,move,-697+207*(m-1),298-394*m)
 n.animation_data.action.name='Three seats and two pairs of pendants • '+key
 z=node(n,'GeometryNodeSetPosition',85,734)
 connect(n,z,0,g);connect(n,z,'Offset',result);output(n,z,347,782)
 o.modifiers.new(NAME,'NODES').node_group=n
 o.data.update();o.update_tag()
 return len(sets),len(n.animation_data.action.fcurves)
def apply(sc):
 d=dict(np.load(TRIAL))
 return {k:pin(sc.objects[LABEL+str(k)],k,d) for k in PEOPLE}
def verify(sc):
 for k in PEOPLE:
  ob=sc.objects[LABEL+str(k)]
  n=ob.modifiers[NAME].node_group
  curves=n.animation_data.action.fcurves
  assert len(curves)==(6 if k==137 else 12)
  assert all(abs(c.evaluate(f))<1.e-7 for c in curves for f in (1.,847.86,848.32,1148.39,1151.7,1440.))
  assert all(len(c.keyframe_points)==1215 for c in curves)
 return True
