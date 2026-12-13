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
 if k in s:pull('hdri','2k','hdr',out/(k+'.hdr'))
 else:
  print(k,asset.keys(),a[k].get('dimensions'))
  for part in ['Diffuse','nor_gl','Rough']:
   if part in asset:
    pull(part,'2k','jpg',out/(k+'_'+part+'.jpg'))
with fut.ThreadPoolExecutor(4) as pool:list(pool.map(fetch,'fine_grained_wood rough_wood dark_wood wood_floor_deck wood_table_worn wood_planks_grey green_metal_rust rusty_painted_metal blue_metal_plate painted_plaster_wall white_plaster_02 concrete_wall_007 concrete_floor_worn_02 concrete_layers_02 mossy_rock coast_land_rocks_01 qwantani_sunset_puresky rosendal_park_sunset_puresky fish_hoek_beach'.split()))
