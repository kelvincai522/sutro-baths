import requests,sys
from pathlib import Path
import concurrent.futures as cf
import json
here=Path(__file__).resolve().parent/'ground'
def request(k):
 name,kind=k
 base='https://tnmaccess.nationalmap.gov/api/v1/products'
 params={'bbox':'-122.528,37.775,-122.498,37.792','datasets':kind,'max':140,'outputFormat':'JSON'}
 r=requests.get(base,params=params,timeout=20)
 print(name,r.status_code,r.url,len(r.content),r.text[:95])
 if r.ok:
  (here/(name+'.json')).write_bytes(r.content)
  for x in r.json()['items'][:3]:print(x['title'],x['downloadURL'])
use={'tiles':'Digital Elevation Model (DEM) 1 meter','lidar':'Lidar Point Cloud (LPC)'}
with cf.ThreadPoolExecutor(3) as pool:list(pool.map(request,use.items()))
