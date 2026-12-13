"""Verify seated contact, shoulders, hands and direction of gaze in isolation."""
import numpy as np,sys,bpy
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from islanders import Pose
from signallead import Patron,Observers
from onlookers import actor,company
src=root/'scene'/'RIBBON.blend'
names=[company()[445]['name'],'Sea bathing • 445']
sc=bpy.context.scene
with bpy.data.libraries.load(str(src),link=False) as (a,b):
 b.objects=names[:]
for o in b.objects:
 for q in [o,o.parent]:
  if q.name not in sc.objects:sc.collection.objects.link(q)
  for c in getattr(getattr(q.animation_data,'action',0),'fcurves',[]):
   if c.data_path in ('hide_viewport','hide_render'):c.mute=True
  q.hide_viewport=False
ob=sc.objects[names[0]];rig=ob.parent;extra=sc.objects[names[1]]
args=sys.argv[sys.argv.index('--')+1:]
if 'stage' in args:
 import pensive
 print('Acting',pensive.apply(sc,isolated=True),flush=True)
 import patella;print('Seat relief',patella.apply(sc,[445]),flush=True)
actor=Patron(rig,Observers())
d=np.load('geometry/people/bm00.npz')
hand=[d['w'][:,j]>.84 for j in (9,16)]
mask=np.zeros(len(d['v']),bool)
mask[d['f'][d['mi']==6]]=True
def xyz(o,dg):
 e=o.evaluated_get(dg);p=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',p.ravel())
 m=np.array(e.matrix_world)
 return p@m[:3,:3].T+m[:3,3]
rows=[];places=[];states=[];joint=[]
for f in (range(517,627) if args else [549,556,568,578,589]):
 sc.frame_set(f);p=Pose(actor,float(f));dg=bpy.context.evaluated_depsgraph_get()
 pts=xyz(ob,dg)
 mat=np.array(rig.matrix_world)
 v=(pts-mat[:3,3])@mat[:3,:3]
 if f in [549,556,566,568,578,589,605]:
  print('Seat sample',f,'hip',mat[:3,3].round(3),'Chest',np.array(p.pos('Chest')).round(3),flush=True)
  for j,suf in enumerate(('.L','.R')):
   print(suf,'shoulder,elbow,wrist',*[np.array(p.pos(q+suf)).round(3) for q in ('Upper arm','Forearm','Hand')], 'knuckles',v[hand[j]].mean(0).round(3),'floor',pts[hand[j],2].min().round(4),flush=True)
  print('Knees',np.array(p.pos('Shin.L')).round(3),np.array(p.pos('Shin.R')).round(3),'cloth',np.min(pts[mask,2]).round(3),flush=True)
 if 'stage' in args:
  metrics=[]
  for j,hh in enumerate(hand):
   xyz0=pts[hh]
   u=xyz0[:,0]-18.99
   zbase=np.where(np.abs(u-.095-np.clip(np.rint((u-.095)/.11),0,2)*.11)<.018,1.565,1.5545)
   side=np.abs(xyz0[:,1]-56.07)
   d=np.maximum.reduce([xyz0[:,2]-zbase,side-.3015,-u])
   metrics.extend([float(d.min()),float(np.mean(d<0.)),float(xyz0[:,2].min())])
  rows.append([f,*metrics])
  places.append(v[hand[0]|hand[1]])
  for suffix in ('.L','.R'):
   states.append(np.array(p.absolute('Hand'+suffix).to_matrix()))
   joint.append(np.array(p.pos('Hand'+suffix)))
if rows:np.savetxt('geometry/close/palm-seat.txt',rows,fmt='%.6f')

if rows:np.savez('geometry/close/seat-points.npz',p=np.stack(places),rot=np.stack(states).reshape(-1,2,3,3),wrist=np.stack(joint).reshape(-1,2,3),left=np.array([hand[0].sum()]))
