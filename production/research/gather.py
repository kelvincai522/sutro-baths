import os,json,requests,concurrent.futures as futures,time
from bs4 import BeautifulSoup as BS
from PIL import Image, ImageDraw,ImageFont
from pathlib import Path
photos=[]
Path('ref').mkdir(exist_ok=True)
for it in BS(open('osf.html').read(),'lxml').select('a.swipebox[title]'):
 url='https://opensfhistory.org'+it['href']
 if not url.endswith('.jpg'):continue
 no='W'+str(len(photos)+1).zfill(2)
 photos.append(dict(no=no,source='Western Neighborhoods Project',title=it['title'],url=url,record=url.replace('/Download/','/Display/'),credit=url.split('/')[-1][:-4]))
for it in json.load(open('nps.json'))['Results']:
 a=it['Asset']
 no='N'+str(it['ItemNumber']).zfill(2)
 photos.append(dict(no=no,source='National Park Service',title=a.get('Title','')+' '+a.get('AltText',''),url='https://www.nps.gov/npgallery/GetAsset/'+a['AssetID'],record='https://www.nps.gov/media/photo/gallery-item.htm?gid=1CEADB42-155D-4519-3E9EDB354A5020E1&id='+a['AssetID']+'&pg=131413',credit=a.get('ConstraintsInformation',{}).get('Constraint','')))
json.dump(photos,open('list.json','w'),indent=1)
def getimg(e):
 p=Path('ref/'+e['no']+'.jpg')
 if p.exists():return
 try:
  time.sleep(.27)
  for url in [e['url'],e['url']+'/proxy/hires?' if e['no'].startswith('N') else e['url'].replace('/Download/','/Image/300/')]:
   r=requests.get(url,timeout=25)
   if r.status_code==200 and r.content.startswith(b'\xff\xd8'):
    p.write_bytes(r.content)
    return
  print(e['no'],r.status_code,r.content[:30])
 except Exception as er:print(er)
with futures.ThreadPoolExecutor(max_workers=4) as pool:
 list(pool.map(getimg,photos))
for i in range(0,len(photos),30):
 sheet=Image.new('RGB',(1500,1350),'#1a1b1e')
 d=ImageDraw.Draw(sheet)
 for n,e in enumerate(photos[i:i+30]):
  x,y=n%5*300,n//5*225
  p=Path('ref/'+e['no']+'.jpg')
  if p.exists():
   pic=Image.open(p)
   pic.thumbnail((298,200))
   sheet.paste(pic,(x+(300-pic.width)//2,y))
  d.text((x+5,y+198),e['no']+' '+e['title'][:31],fill='#ffffff',font=ImageFont.load_default(15))
 sheet.save('refs'+str(i)+'.jpg',quality=93)
