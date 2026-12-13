"""Coastal bathymetry and aeration masks in the rest coordinates of the Pacific surface."""
from scipy.spatial import cKDTree
import numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
x=np.concatenate((np.float32([-3100,-1250,-645,-415,-298,-214]),np.linspace(-181,-.378,322,dtype='f')))
y=np.concatenate((np.float32([-3418,-1412,-718,-294,-129,-50]),np.linspace(-18,191,271,dtype='f'),np.float32([240,420,871,1500,3200])))
v=np.column_stack([x.ravel() for x in np.meshgrid(x,y)])
def margin(name):
 vert=np.load(p/(name+'_ground.npz'))['v']
 shore=vert[np.abs(vert[:,2]+2.709)<.44,:2]
 t=cKDTree(shore)
 d=t.query(v)[0];print(name,len(shore),len(v),np.sum(d<3.))
 return d
lobos=margin('lobos')
reef=margin('reef')
jetty=margin('revetment')
distance=np.minimum(lobos,np.minimum(reef,jetty*1.51))
white=np.exp(-(distance/3.18)**1.65)
dark=np.exp(-((distance-.49)/3.84)**2)
perch=np.exp(-((distance-4.93)/4.036)**2)
np.savez(p/'tideline.npz',xy=v,d=np.float32(np.column_stack((white,dark,perch))))
