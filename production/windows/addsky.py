from pathlib import Path
import requests,hashlib,time,json,concurrent.futures as fut
a=json.load(open('ph.json'));s=json.load(open('skies.json'))
out=Path('ph');out.mkdir(exist_ok=True)
def get(u,meta=False):
 for attempt in range(4):
  try:
   r=requests.get(u,timeout=50,headers={'User-Agent':'Sutro Historical Reconstruction/1.0'})
   r.raise_for_status()
   return r.json() if meta else r.content
  except Exception as er: print(er);time.sleep(.55)
def fetch(k):
 p=out/(k+'.json')
 if not p.exists():p.write_text(json.dumps(get('https://api.polyhaven.com/files/'+k,True)))
 asset=json.load(open(p))
 if not asset:return
 def pull(part,siz,ext,filename):
  if filename.exists():return
  d=asset[part][siz][ext]
  payload=get(d['url'])
  if payload and hashlib.md5(payload).hexdigest()==d['md5']:filename.write_bytes(payload)
  else:print('failed',k,part)
 if k in s:pull('hdri','4k','hdr',out/(k+'.hdr'))
 else:
  print(k,asset.keys(),a[k].get('dimensions'))
  for part in ['Diffuse','nor_gl','Rough','Displacement']:
   if part in asset and '2k' in asset[part] and 'jpg' in asset[part]['2k']:
    pull(part,'2k','jpg',out/(k+'_'+part+'.jpg'))
with fut.ThreadPoolExecutor(4) as pool:list(pool.map(fetch,'aristea_wreck_puresky kloofendal_38d_partly_cloudy_puresky quarry_04_puresky qwantani_late_afternoon_puresky mud_road_puresky kloppenheim_05_puresky kloofendal_misty_morning_puresky kloofendal_overcast_puresky rocky_ridge_puresky kloppenheim_07_puresky evening_road_01_puresky'.split()))
