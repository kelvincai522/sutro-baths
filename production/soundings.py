"""The drop from the rings. The launch, swing and flight through first contact are unchanged.
Y in metres, speed in metres per frame at 24 Hz. Zero vertical displacement after the first reach."""
import numpy as np
KNOTS=np.array([(609.,0.,0.),(612.,-.004,-.006),(613.,-.027,-.052),(615.,-.149,-.087),
 (617.,-.345,-.076),(619.,-.485,-.054),(622.,-.575,-.0083),(624.,-.57,.017),(627.,-.477,.038),
 (630.,-.312,.0568),(634.,-.118,.044),(637.,-.023,.017),(640.,0.,0.)])
def offset(f):
 x=np.clip(np.asarray(f,dtype=np.float64),KNOTS[0,0],KNOTS[-1,0])
 i=np.clip(np.searchsorted(KNOTS[:,0],x,side='right')-1,0,len(KNOTS)-2)
 t,v,d=np.moveaxis(KNOTS[i],-1,0)
 t2,v2,d2=np.moveaxis(KNOTS[i+1],-1,0)
 u=(x-t)/(t2-t)
 return v+(v2-v)*u*u*(3.-2.*u)+(t2-t)*u*(u-1.)*((u-1.)*d+u*d2)
def apply(sc):
 import bpy
 ob=sc.objects['The flying rings  ·  443'].parent
 fc=ob.animation_data.action.fcurves.find('location',index=2)
 arr=np.zeros((len(fc.keyframe_points),2),'f')
 fc.keyframe_points.foreach_get('co',arr.ravel())
 frames=np.unique(np.concatenate((arr[:,0],np.arange(609.,640.001,.25))))
 z=np.array([fc.evaluate(f) for f in frames])
 base=np.column_stack((frames,z+offset(frames)))
 assert abs(offset(622)+.575)<1e-5
 kp=fc.keyframe_points
 kp.add(len(base)-len(arr))
 kp.foreach_set('co',np.ascontiguousarray(base,'f').ravel())
 ix=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
 kp.foreach_set('interpolation',np.full(len(kp),ix,np.int32))
 fc.update()
 ob.animation_data.action.update_tag();ob.update_tag()
 assert np.allclose(np.array([fc.evaluate(f) for f in frames]),base[:,1],atol=2e-5)
 return len(base),fc.evaluate(622),fc.evaluate(609),fc.evaluate(640)
