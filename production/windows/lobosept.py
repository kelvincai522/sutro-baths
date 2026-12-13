"""Collect a small area of the publicly released USGS SF B23 survey.
The rocky headlands are a measured reference. The pool complex itself is
rebuilt from the historic records and pre-fire survey, not modern data."""
from pathlib import Path
import numpy as np,laspy,pyproj,json
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import itertools
P=Path(__file__).resolve().parent/'ground'
C=P/'ept'
origin=json.loads((C/'ept.json').read_text())
assert origin['dataType']=='laszip' and origin['srs']['horizontal']=='3857'
box=origin['bounds']
A=pyproj.Transformer.from_crs(26910,3857,always_xy=True)
B=pyproj.Transformer.from_crs(3857,26910,always_xy=True)
west,east,south,north=542659.,543040.,4181375.,4181813.
bbox=A.transform_bounds(west,south,east,north)
def get(k,tree):
 parts=k.split('-')
 if len(parts)!=4 or not all(x.isdecimal() for x in parts):raise ValueError('Invalid EPT key')
 folder,suffix=('ept-hierarchy','.json') if tree else ('ept-data','.laz')
 dest=C/folder/(k+suffix)
 if not dest.is_file():raise FileNotFoundError(dest)
 return dest
def walk(k):
 data=json.loads(get(k,True).read_text())
 keys=[]
 for token,n in data.items():
  d,x,y,z=map(int,token.split('-'))
  r=(box[3]-box[0])/2**d
  a,b,c=np.array(box[:3])+r*np.array([x,y,z])
  if a>bbox[2] or b>bbox[3] or a+r<bbox[0] or b+r<bbox[1] or c>131 or c+r<-12:continue
  if n==-1:
   assert token!=k
   keys+=walk(token)
  elif n:keys.append((token,n))
 return keys
def extract(pair):
 k,n=pair
 q=laspy.read(get(k,False))
 assert len(q)==n
 x,y=B.transform(np.asarray(q.x),np.asarray(q.y));z=np.asarray(q.z)
 active=(x>=west)&(x<east)&(y>=south)&(y<north)&(z>=-12)&(z<=130)
 a=np.column_stack((x[active]-542800,y[active]-4181500,z[active],q.intensity[active],np.asarray(q.classification)[active],np.asarray(q.return_number)[active]))
 return np.float32(a)
if __name__=='__main__':
 pairs=walk('0-0-0-0')
 print('Tiles',len(pairs),'survey points',sum(q[1] for q in pairs),flush=True)
 (P/'eptpairs.json').write_text(json.dumps(pairs))
 points=[]
 with ThreadPoolExecutor(6) as pool:
  for i,r in enumerate(pool.map(extract,pairs)):
   if i%30==0:print(i,len(points),flush=True)
   if len(r):points.append(r)
 clouds=np.concatenate(points)
 print('Reference points',clouds.shape,'classes',dict(Counter(clouds[:,4].astype(int))),flush=True)
 np.save(P/'point_lobos.npy',clouds)
