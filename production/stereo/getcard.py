"""Read public scans using the Library of Congress catalog's download field."""
from census import *
from PIL import Image
import hashlib,codecs
cardsdir=ROOT/'stereo'/'originals'
cardsdir.mkdir(exist_ok=True)
def read(q):
 pk=q['pk'];item=json.loads((folder/(str(pk)+'.json')).read_text())
 assert item['item']['rights_information']=='No known restrictions on publication.'
 d=item['resources'][0]
 k=d['item']
 assert k.startswith('1s10')
 source=d['larger']
 path=cardsdir/(k+'.tif')
 if not path.exists():
  if not source.endswith('.tif'):return k,source
  try:
   res=requests.get(source,timeout=(9,42))
   if res.status_code!=200:return k,res.status_code
   if res.content[:4] not in (b'II*\x00',b'MM\x00*'):return k,'format',len(res.content)
   path.write_bytes(res.content)
  except Exception as e:return k,str(e)[:112]
 im=Image.open(path)
 im.verify()
 return k,im.size,im.mode,path.stat().st_size,d['larger_s']
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:
  for x in pool.map(read,cards):print(x,flush=True)
