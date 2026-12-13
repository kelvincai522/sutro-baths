from pathlib import Path
import requests,hashlib,time,json,concurrent.futures as fut
import sys
root=Path(__file__).resolve().parents[1]
out=root/'assets'/'scans'
out.mkdir(exist_ok=True)
models=json.loads((out.parent/'phmodels.json').read_text())
def get(u,meta=False):
 for attempt in range(3):
  try:
   r=requests.get(u,timeout=72,headers={'User-Agent':'Sutro Historic Baths Reconstruction/1.0'})
   r.raise_for_status()
   return r.json() if meta else r.content
  except Exception as er:
   if attempt==2:print(er)
   time.sleep(.6)
def thumb(k):
 p=out/(k+'.jpg')
 if p.exists():return
 q=get('https://cdn.polyhaven.com/asset_img/thumbs/'+k+'.png?width=350&height=350')
 if q:p.write_bytes(q)
def fetch(k):
 name,*levels=k.split(':')
 k=name
 level=levels[0] if levels else '2k'
 path=out/k
 path.mkdir(exist_ok=True)
 meta=path/'map.json'
 if not meta.exists():meta.write_text(json.dumps(get('https://api.polyhaven.com/files/'+k,True)))
 desc=json.loads(meta.read_text())['gltf'][level]['gltf']
 for node in [desc]+list(desc['include'].values()):
  fname=node['url'].split('/')[-1]
  f=path/fname
  if f.exists():
   assert hashlib.md5(f.read_bytes()).hexdigest()==node['md5']
   continue
  v=get(node['url'])
  if v and hashlib.md5(v).hexdigest()==node['md5']:
   f.write_bytes(v)
  else:print('Failed',node['url'],flush=True)
 print(k,level,sum(f.stat().st_size for f in path.iterdir()),flush=True)
if __name__=='__main__':
 with fut.ThreadPoolExecutor(4) as pool:
  if 'previews' in sys.argv:
   sel=[k for k in models if any(x in k for x in ('boulder','rock','coast','cliff','shrub'))]
   list(pool.map(thumb,sel))
  else:
   list(pool.map(fetch,sys.argv[1:]))
