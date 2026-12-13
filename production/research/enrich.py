"""Collect the listed archives' descriptive dates, accession data and public record links."""
import requests,shutil,os,re,json,time,sys,io
from pathlib import Path
from PIL import Image
from urllib.parse import urljoin,urlparse
from bs4 import BeautifulSoup as BS
here=Path(__file__).resolve().parent
base=json.loads((here/'list.json').read_text())
URLS={}
def get(src,file,delay=1.1):
 if file.exists():return file.read_bytes()
 host=urlparse(src).netloc
 dt=time.monotonic()-URLS.get(host,0.)
 if dt<delay:time.sleep(delay-dt)
 URLS[host]=time.monotonic()
 try:
  r=requests.get(src,timeout=15,headers={'User-Agent':'Sutro Baths historical image reference project'})
  if r.status_code!=200:
   print('HTTP',r.status_code,src,flush=True)
   if r.status_code in [403,429]:raise RuntimeError('Stop for '+host)
   return None
  data=r.content
  if file.suffix=='.jpg':
   image=Image.open(io.BytesIO(data))
   if image.width<171 or image.height<121:return None
  file.write_bytes(data)
 except (requests.RequestException,OSError) as e:
  print(e)
  return None
 return data
def loc():
 a=json.load(open(here/'loc.json'))['results']
 q=[]
 for i in [1,*range(20,32),33,34,35]:
  r=a[i-1];tag='L%02d'%(1+len(q))
  rec=r['links']['item'].replace('/pictures/','/')
  src=r['image']['full']
  file=here/'ref'/(tag+'.jpg')
  # The Library provides several digital sizes for most stereographs.
  data=get(re.sub('r.jpg$','v.jpg',src),file,.708)
  if not data:data=get(src,file,.81)
  if not data:continue
  q.append(dict(no=tag,source='Library of Congress',record=rec,title=r['title'],credit=r.get('creator') or '',num=r['call_number'].split(' [')[0].strip(),date=r.get('created_published_date','').rstrip('.'),kind=r.get('medium_brief','').strip(),url=src))
  print(tag,Image.open(file).size,rec,r['title'][:34],flush=True)
  (here/'loc-short.json').write_text(json.dumps(q,indent=1))
def wp():
 extra={}
 records=[]
 for e in base:
  n=e['no']
  if n.startswith('N'):continue
  data=get(e['record'],here/'html'/(n+'.html'))
  if not data:print('Skip',n);continue
  soup=BS(data,'html.parser')
  gettxt=lambda s:' '.join(soup.select_one(s).stripped_strings).strip() if soup.select_one(s) else ''
  a=gettxt('.imgmeta div.sub')
  e['desc']=a
  e['date']=gettxt('.imgmeta h2 span.sub')
  e['credit_line']=gettxt('.imgmeta i.imgcitation')
  for link in soup.select('a[title][href*="Display/"]'):
   name=link.get('title','')
   if 'sutro bath' not in name.lower():continue
   path=urljoin(e['record'],link['href'])
   if any(rec['record'].split('/')[-1]==path.split('/')[-1] for rec in base):continue
   if not re.fullmatch(r'https://opensfhistory.org/Display/(?:wnp[^/]{1,20}/)?wnp[^/]{1,36}\.jpg',path):continue
   extra[path]=name
  print(n,e['date'],a[:52],flush=True)
  records.append(e)
  (here/'west-dates.json').write_text(json.dumps(records,indent=1))
  (here/'west-extra.json').write_text(json.dumps(extra,indent=1))
if __name__=='__main__':
 for n in sys.argv[1:]:{'loc':loc,'wp':wp}[n]()
