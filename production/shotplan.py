from studio import *
def track():
 ob=scene.camera
 import sys
 plan=sys.argv[sys.argv.index('route')+1] if 'route' in sys.argv else 'route'
 vals=np.load(ROOT/'geometry'/(plan+'.npy'))
 frames=np.arange(1,len(vals)+1,dtype='f')
 animate(ob,'location',frames,vals[:,:3])
 ob.rotation_mode='QUATERNION'
 rot=[tuple((rv(-rad(pan))@rx(rad(pitch+90))@rv(rad(roll))).to_quaternion()) for pan,pitch,roll in vals[:,3:6]]
 for i in range(1,len(rot)):
  if np.dot(rot[i-1],rot[i])<0:rot[i]=tuple(-s for s in rot[i])
 animate(ob,'rotation_quaternion',frames,rot)
 animate(ob.data,'lens',frames,vals[:,6])
 # Physical focus on a full-frame wide lens, only slight falloff on foreground and distant galleries.
 ob.data.dof.use_dof=True;ob.data.dof.aperture_fstop=3.4;ob.data.dof.aperture_blades=9
 animate(ob.data,'dof.focus_distance',frames,vals[:,7])
 if plan.startswith('sub'):
  animate(ob.data,'dof.aperture_fstop',[1,301,394,417,439,448,476,499,521,528,541,572,656,721,789,899,1003,1137,1201,1344,1441],[3.6,3,2.14,2.36,4.29,6.11,4.6,4.6,5.7,5.6,3.29,2.861,2.57,2.11,2.17,3.34,3.56,2.6,2.77,3.66,4.1])
  animate(ob.data,'clip_start',[1,416,441,454,469,497,517,532,544,1441],[.045,.045,.193,.193,.075,.075,.192,.193,.045,.045])
 else:
  animate(ob.data,'dof.aperture_fstop',[1,301,394,456,532,656,721,789,899,1003,1137,1201,1344,1441],[3.6,3,1.86,2.14,2.85,2.57,2.11,2.17,3.34,3.56,2.6,2.77,3.66,4.1])
 for name,t in [('01    South promenade',0),('02    Raised deck',7.85),('03    The plunge',15.65),('04    Under the glass',18.67),('05    The overarm',22.15),('06    Flying rings',24.33),('07    North toboggan',28.1),('08    High dive',33.67),('09    The clock',39.85),('10    Warm pools',44.83),('11    The iron and glass hall',53.21)]:mark(name,int(t*24)+1)
 scene.frame_set(1);log('Continuous camera and focus pull')
