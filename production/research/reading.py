"""Consult only the online archive's watermarked research copies to distinguish scenes.
The companion ships a link to each original record, no SF Memory images.
"""
from sfmemory import *
import io,sys
from PIL import Image,ImageDraw
folder=p/'html'/'memory'/'study'
folder.mkdir(exist_ok=True)
def proof(label,rows):
 m=4;tw,th=332,248
 whole=Image.new('RGB',(tw*m,th*((len(rows)+m-1)//m)),(28,29,31))
 d=ImageDraw.Draw(whole);misses=0
 for i,key in enumerate(rows):
  f=folder/(key+'.jpg')
  if not f.exists():
   time.sleep(1.12)
   s=page(key,'')
   if not s:continue
   a=next((a for a in s.select('a[href]') if 'DOWNLOAD' in a.get_text()),None)
   if not a:continue
   src=urljoin(base,a['href'])
   try:
    q=requests.get(src,timeout=(6,14))
    if q.status_code!=200 or not q.content.startswith(b'\xff\xd8'):
     print('No image',key,q.status_code,len(q.content),flush=True)
     misses+=1
     if misses>2:break
     continue
    pic=Image.open(io.BytesIO(q.content));pic.verify()
    f.write_bytes(q.content);misses=0
   except Exception as e:
    misses+=1
    if misses>2:break
    print(key,e,flush=True);continue
  im=Image.open(f);im.thumbnail((tw-6,th-23),Image.Resampling.LANCZOS)
  x,y=tw*(i%m),th*(i//m);whole.paste(im,(x+(tw-im.width)//2,y))
  d.text((x+5,y+th-18),key,fill='#dfbe9e')
  print('Read',key,len(f.read_bytes()),flush=True)
 whole.save(folder/(label+'.jpg'),quality=91)
if __name__=='__main__':
 data1=json.loads((p/'memory-source.json').read_text())
 if sys.argv[1]=='postcard':proof('postcard',sorted(q['id'] for q in data1 if q['id'].startswith('sfm001-')))
 if sys.argv[1]=='south':proof('south',[q['id'] for q in data1 if q['id'].startswith(('sfm002','sfm003','sfm005','sfm012','sfm015')) and '1985' not in q['date']])
 if sys.argv[1]=='crow':
  rows=sorted(q['id'] for q in data1 if q['id'].startswith('sfm019-'))
  proof('crow1',rows[:20]);proof('crow2',rows[20:])
