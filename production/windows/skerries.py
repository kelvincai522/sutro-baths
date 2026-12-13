"""Small emergent reef in the distance. A joint estimate from the
1903 nautical chart, NOAA elevation samples and the Cliff House views.
"""
from projected import *
field=np.load(D/'searock.npz')
arr=Sequence()
def cap(index,origin,size,angles,crest=None,lod=1):
 name=stones[index]
 scan=library[name]
 mesh=scan['levels'][lod][0]
 points=np.load(P/(mesh+'.npz'))['v']
 rota=Rotation.from_euler('xyz',angles).as_matrix()
 scale=np.divide(size,scan['span'])
 p=np.float32(origin)
 q=(points*scale)@rota.T
 if crest:p[2]=crest-np.max(q[:,2])
 assert np.min(q[:,2])+p[2]<.29
 arr.append(name,p[None,:],rota[None,:,:],scale[None,:],lod)
 return p,q+p
for a in [
(0,(-105.21,333.,.9),(10.3,17.26,8.57),(.37,-.31,-.36),4.474),
(2,(-94.46,327.5,1.),(11.4,19.41,8.29),(.29,.09,.28),4.773),
(3,(-90.13,327.,1.),(8.7,13.52,6.27),(.23,.314,-.821),4.041),
(4,(-107.,331.,1.),(9.713,8.27,7.44),(.372,-.031,.553),3.87),
(1,(-110.23,335.,1.),(4.62,6.8,4.62),(.098,-.09,-.525),2.667),
(1,(-97.4,330.,1.),(6.4,11.3,5.54),(.327,.352,.623),3.57),
(2,(-93.45,318.,.7),(5.9,8.34,4.497),(.292,.173,-1.743),2.18),
(3,(-103.197,326.35,.6),(5.1,6.21,4.82),(.326,-.544,1.281),2.61),
(1,(-85.88,331.,.91),(3.4,7.45,5.),(.11,.25,-.07),2.483),
(2,(-298.41,31.041,.623),(29.5,33.19,24.7),(.378,.12,.925),12.519),
(0,(-297.05,39.6,.7),(26.7,25.7,21.2),(.05,-.35,2.24),11.9),
(3,(-313.92,32.36,1.),(13.8,15.6,12.41),(.25,.16,-.35),6.719),
(1,(-283.81,19.86,1.),(14.81,18.5,14.9),(-.23,.714,1.117),6.92)]:
 p,q=cap(*a)
 if p[1]>310.:
  # Range and height remain controlled by the measured shoal, with
  # sub-grid blocks translated to the elevation of the breaking wave.
  print(a[0], np.round(p,1),'projected extent',np.ptp(camera(camvec(103,1648),q),axis=0).round(1))
arr.finish('skerries')
