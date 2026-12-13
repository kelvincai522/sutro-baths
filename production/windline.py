"""Before the basket and the dive, two gulls cut south along the glass."""
import numpy as np, math
from shoreflight import path as late,gulls
from frustum import projection
def early(i,fr):
 # Keep the body axes, trajectory, airspeed and bank in step with one another.
 params=[(-8.62,127,5.028,10.14,2.9,gulls[0][5],3.02,[(-1.92,-.86),(1.5,2.46)]),(-12.51,186,8.438,9.28,1.27,gulls[1][5],3.31,[(-3.06,-2.43),(-1.14,-.12),(1.96,2.89)])]
 prev=gulls[i]
 try:
  gulls[i]=params[i]
  return late(i,fr)
 finally:gulls[i]=prev
def interval(i):
 a,b=([(46,298),(87,350)])[i]
 return a,b
def sequence(i):
 a,b=interval(i)
 fr=np.arange(a-2.,b+2.005,.5)
 xyz,ang,speed,theta,beat=early(i,fr)
 t=(fr-a)/24.
 gl=np.sin(3.413*t-.48*i)*np.cos(t*1.648)
 weights=[]
 for sign in (-1,1):weights.append((1.-beat)*np.clip(gl*sign,0.,1.))
 n=16;ind=theta*n/(math.pi*2.)
 for j in range(n):weights.append(beat*np.clip(1.-np.abs((ind-j+.5*n)%n-.5*n),0.,1.))
 return fr,xyz,ang[:,::-1],np.stack(weights).T
def replace_curve(fc,fr,values,mode='LINEAR'):
 # Preserve the complete original set of keys. Only replace the earlier window.
 import bpy
 old=np.empty((len(fc.keyframe_points),2),'f')
 fc.keyframe_points.foreach_get('co',old.ravel())
 pts=np.r_[np.column_stack((fr,values)),old[old[:,0]>=1000]]
 assert np.min(np.diff(pts[:,0]))>.01
 keys=fc.keyframe_points;keys.clear();keys.add(len(pts))
 keys.foreach_set('co',np.array(pts,dtype='f').ravel())
 interp=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items[mode].value
 keys.foreach_set('interpolation',np.full(len(pts),interp,np.int32))
 fc.update()
def begin(o,start,stop):
 for c in o.animation_data.action.fcurves:
  if c.data_path in ('hide_render','hide_viewport'):
   val=float(c.evaluate(580.))
   fr=[1,start-1,start,stop,stop+1] if start>1 else [1,stop,stop+1]
   values=[val,val,1.-val,1.-val,val] if start>1 else [1.-val,1.-val,val]
   replace_curve(c,fr,values,'CONSTANT')
def apply(sc):
 n=0
 for o in sc.objects:
  if o.name.startswith(('Sea • southern arm','Land’s End • surf rocks','Point Lobos • eroded','Intertidal rock • outer','Stone embankment • west','Sea wall • overflow','Pacific • ocean swell','Pacific • haze along')):
   # The western lights are behind the camera by the time the swimmer enters.
   begin(o,1,474)
   if 'Detail from frame' in o:o['Detail from frame']=1
   n+=1
 assert n==8,n
 ocean=sc.objects['Pacific • ocean swell breaking toward shore']
 assert all(min(k.co[0] for k in c.keyframe_points)<1. for c in ocean.data.shape_keys.animation_data.action.fcurves)
 for i in range(2):
  o=sc.objects['Western gull • %02d'%(i+1)]
  begin(o,*interval(i))
  fr,pos,rot,wing=sequence(i)
  for c in o.animation_data.action.fcurves:
   if c.data_path in ('location','rotation_euler'):
    replace_curve(c,fr,(pos if c.data_path=='location' else rot)[:,c.array_index])
  k=o.data.shape_keys
  for j,sk in enumerate(k.key_blocks[1:]):
   fc=k.animation_data.action.fcurves.find(sk.path_from_id('value'))
   replace_curve(fc,fr,wing[:,j])
  o['Detail from frame']=interval(i)[0]
  o['Movements']='Two independent passes, on the approach and the departure.'
 for f in (1,56,72,108,156,237,362,440,482,576,577,729,1040,1041,1221,1440):
  sc.frame_set(f)
  assert ocean.hide_render==(474<f<1041)
  for i in range(2):
   o=sc.objects['Western gull • %02d'%(i+1)]
   if not o.hide_render:
    ref=(early if f<600 else late)(i,np.array([f]))
    assert np.max(abs(np.array(o.location)-ref[0][0]))<.00025
    assert abs(sum(z.value for z in o.data.shape_keys.key_blocks[3:])-ref[-1][0])<1.e-4
 sc.frame_set(1)
 return n
if __name__=='__main__':
 cam=np.load('geometry/sub8.npy')
 for i in range(2):
  a,b=interval(i);f=np.arange(a,b+1)
  pts,rot,speed,_,beat=early(i,f)
  p=cam[f-1]
  s=(pts-p[:,:3])*(p[:,0]/(p[:,0]-pts[:,0]))[:,None]+p[:,:3]
  u,y,z=projection(pts,p).T
  see=(s[:,1]>0)&(s[:,1]<83.6)&(s[:,2]<12.62)&(s[:,2]>1.41)&(u>0)&(u<1)&(y>0)&(y<1)&(z>0)
  print('Gull',i, f[see][[0,-1]],'X',u[see].min().round(3),u[see].max().round(3),'height',pts[see,2].min().round(3),'air speed',speed.min().round(2),speed.max().round(2))
  print('yaw',rot[see,0].min().round(3),rot[see,0].max().round(3))
  for j in np.flatnonzero(see)[::12]:
   print(f[j],np.rint([u[j]*3840,y[j]*2160]).astype(int),'width',round(p[j,6]/36*3840*1.392/z[j]),'beat',round(beat[j],2))
  assert not see[:5].any() and not see[-5:].any()
