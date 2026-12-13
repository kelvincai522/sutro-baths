from pathlib import Path
import bpy,sys,numpy as np
R=Path.cwd();sys.path[:0]=[str(R),str(R/'billow')]
import uncoil as u
from riderweight import *
from slidecheck import distances
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=bpy.context.scene;body=s.objects[BODY]
d=body.data
ids=[(g.name,g.index) for g in body.vertex_groups]
a=np.zeros((len(d.vertices),len(body.vertex_groups)),np.float32)
for vert in d.vertices:
 for g in vert.groups:a[vert.index,g.group]=g.weight
def pick(names,p=.47):
 idx=[k for name,k in ids if any(name.startswith(b) for b in names)]
 return a[:,idx].sum(1)>p
hand=pick(['Forearm','Hand'],.28)
head=pick(['Head','Neck','Lids','Jaw','Eye'])
cm=pick(['Thigh','Shin','Foot','Lumbar','Pelvis'],.99995)
feet=pick(['Foot','Shin'],.91)
torso=~pick(['Forearm','Hand','Upper arm','Collar'],.05)
print('Vert groups',len(d.vertices),np.sum(hand),np.sum(torso),np.sum(cm),np.sum(feet))
def at(f):
 s.frame_set(int(f),subframe=float(f-int(f)))
 a=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
 co=np.empty((len(a.data.vertices),3),'f')
 a.data.vertices.foreach_get('co',co.ravel())
 world=np.asarray(a.matrix_world)
 return co@world[:3,:3].T+world[:3,3]
print('World',len(at(705)))
d.calc_loop_triangles()
faces=np.empty((len(d.loop_triangles),3),'i')
d.loop_triangles.foreach_get('vertices',faces.ravel())
bin0=faces[torso[faces].all(1)]
bins=faces[hand[faces].all(1)]
def run(time,label):
 vs=[];gaps=[]
 for f in time:
  v=at(f)
  x=v[:,0]-X0;u=Y0-v[:,1];z=v[:,2]
  surf,grad=plate(u)
  h=(z-surf-camber(x))/np.sqrt(1.+grad*grad)
  hw=(abs(x)>.452)&(abs(x)<.598)
  valid=(u>L+.08)|(u<0)
  side=np.where((~valid)&hw,h-.174,10.)
  mid=np.where((~valid)&(abs(x)<.473),h,10.)
  ons=distances(v)
  touch=len(BVHTree.FromPolygons(v.tolist(),bin0.tolist(),all_triangles=True).overlap(BVHTree.FromPolygons(v.tolist(),bins.tolist(),all_triangles=True)))
  gaps.append([f,ons[hand].min(),ons[head].min(),ons[~cm].min(),ons[feet].min(),ons[cm].min(),touch])
  vs.append(v.astype('f'))
 vs=np.array(vs);gaps=np.array(gaps)
 print('Minimum',label,gaps[:,1:6].min(0).round(5),'at',gaps[gaps[:,1:6].argmin(0),0],'intersect faces',int(gaps[:,6].max()))
 print('Touch',gaps[gaps[:,6]>0][::5,:][:5].round(4))
 np.savez(R/'billow'/(label+'.npz'),gaps=gaps,v=vs,hand=hand,feet=feet,head=head,t=times)
 return vs
times=np.arange(696.,727.001,.25)
prev=np.load(R/'billow'/'resting.npz')['v']
print('Bend',u.apply(s))
now=run(times,'checking')
dif=np.linalg.norm(now-prev,axis=2)
for j,ix in enumerate([feet,cm,hand,head]):
 print('delta',j, np.max(dif[:,ix]).round(6))
assert np.max(dif[:,feet])<2.e-6
high=np.array([distances(verts[cm]) for verts in prev])
print('Seat under 5 cm from bed',np.max(dif[:,cm][high<.05]))
assert np.max(dif[:,cm][high<.05])<2.e-6
assert np.max(dif[:,cm])<.00025
for t in [708,712,714,716,718,719,720,721,722,723,724,725]:
 x=dif[times==t][0]
 print(t,'m 75% shift palms and neck',np.round([np.quantile(x[hand],.75),np.quantile(x[head],.75)],4))
bpy.ops.wm.save_as_mainfile(filepath=str(R/'billow'/'checked.blend'),compress=False)
bpy.ops.wm.open_mainfile(filepath=str(R/'billow'/'checked.blend'),load_ui=False,use_scripts=False)
print('Read',u.verify(bpy.context.scene))
