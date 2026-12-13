"""Projection error from subframe sampling of the boat path."""
from pathlib import Path
import bpy,sys,math
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'windows'),str(root)]
from strath import *
name='North from Cliff House • coastal survey'
with bpy.data.libraries.load(str(root/'scene'/'SHOAL.blend')) as (a,b):
 b.objects=[name]
cam=b.objects[0]
scene.collection.objects.link(cam)
scene.camera=cam
def sample():
 rows=[]
 for i0 in range(8,288*8+1):
  f=i0/8.
  scene.frame_set(int(f),subframe=f%1)
  p,q,lens,focus=camera_pose(f)
  xx=cam.rotation_quaternion.normalized()
  radians=min((xx-q).magnitude,(xx+q).magnitude)*2.
  delta=(cam.location-p).length
  error=abs(cam.data.lens-lens)
  focuserr=abs(focus-cam.data.dof.focus_distance)
  projected=(radians+delta/10.)*lens*3840/36.+abs(cam.data.lens-lens)/lens*2204.
  rows.append([f,delta,radians,1.-abs(cam.rotation_quaternion.dot(q)),error,focuserr,projected])
 rows=np.array(rows)
 print('Maxima',rows[:,1:].max(axis=0),flush=True)
 for f in [104,198,240,284]:
  print(f,rows[(f-1)*8,1:])
 for j in [1,2,3,6]:
  print('Maximum',j,rows[rows[:,j].argmax(),0])
sample()
for block in (cam,cam.data):block.animation_data_clear()
keyframes(cam)
sample()
