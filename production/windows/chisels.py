"""Check projected intrusion of the scanned surf rock into the cribwork."""
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
S=Path(__file__).parent/'ground'/'model'/'scans'
d=np.load(S/'revetment.npz');v=d['v'];index=d['index'];names=d['names'];angles=d['r'];scales=d['scale']
track=[]
for a in np.arange(0.,89.2,.157):
 track.append([-11.695+.173*np.sin(a*.047126),a-27.26,5.836+.069*np.cos(.071*a)])
last=track[-1]
for t in np.arange(.12,31.32,.157):
 a=t/29.
 track.append([last[0]+29.*(np.cos(a)-1.),last[1]+29.*np.sin(a),last[2]-.35*a])
last=track[-1]
for t in np.arange(.12,17.,.157):track.append([last[0]-.899*t,last[1]+.435*t,last[2]+.014*t])
track=np.array(track);tree=cKDTree(track[:,:2])
touch,j=tree.query(v[:,:2]);eligible=(touch<4.51)&(v[:,2]>2.14)
clashes=[]
for k in np.nonzero(eligible)[0]:
 src=np.load(S/(names[index[k]]+'.npz'))['v']
 reach=np.max(np.linalg.norm(src*scales[k],axis=1))
 if touch[k]>2.27+reach or v[k,2]+reach+.511<track[j[k],2]:continue
 body=(src*scales[k])@Rotation.from_euler('xyz',angles[k]).as_matrix().T+v[k]
 dist,where=tree.query(body[:,:2])
 elev=track[where,2]-(dist<1.1)*.43-((dist>=1.1)&(dist<2.24))*.226
 if any((dist<2.23)&(body[:,2]>=elev)):
  bound=(body[:,2]-elev)[dist<2.23].max()+.028
  v[k,2]-=bound
  clashes.append(bound)
print(len(clashes),'stones settled under the raised bed',np.percentile(clashes,[10,50,95,100]) if clashes else '')
np.savez(S/'set_rocks.npz',names=names,index=index,v=v,scale=scales,r=angles)
