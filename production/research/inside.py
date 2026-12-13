"""The interior views cross-referenced by the 80 images in the Sutro gallery."""
from enrich import *
def related(caption):
 if any(x in caption.lower() for x in ['museum gift','san francisciana shop','ruins','firefighters']):return False
 return bool(re.search(r"(\binterior|\binside|\bpool|\bbather|\bswim|\bdive|\brings?\b|\bslides?|dressing|ladder|\bdiving|bleacher|lifeguard|promenade|exhibits|\brink|staircase|\btank|\btruss|\bbrass|\bskating|\bcompetition|\bspectator|\bcatwalk)",caption.lower()))
def linked(src,db):
 out={}
 for url,name in src.items():
  if url.split('/')[-1] in db:continue
  if not related(name):continue
  out[url]=name
 return out
def collect():
 db={r['record'].split('/')[-1] for r in base}
 dataset=here/'inside.json'
 records=json.loads(dataset.read_text()) if dataset.exists() else []
 extra=json.loads((here/'west-extra.json').read_text())
 follow=here/'inside-next.json'
 if follow.exists():extra.update(json.loads(follow.read_text()))
 for r in records:db.add(r['record'].split('/')[-1])
 followups={}
 interest=linked(extra,db)
 print('Found',len(interest),'new interiors and associated subjects',flush=True)
 for url,name in interest.items():
  n='I%02d'%(1+len(records))
  code=url.split('/')[-1]
  if code in db:continue
  # Read the public catalogue and the edition explicitly offered for reference use.
  data=get(url,here/'html'/(code+'.html'),1.24)
  if not data:continue
  soup=BS(data,'html.parser')
  a=soup.select_one('a[download][href*="Download/"]')
  if not a:continue
  src=urljoin(url,a['href'])
  if not src.startswith('https://opensfhistory.org/Download/'):continue
  gettxt=lambda s:' '.join(soup.select_one(s).stripped_strings).strip() if soup.select_one(s) else ''
  title=gettxt('.imgtitle')
  e=dict(no=n,record=url,desc=gettxt('.imgmeta div.sub'),date=gettxt('.imgmeta h2 span.sub'),credit=code[:-4],title=title,source='Western Neighborhoods Project',url=src,credit_line=gettxt('.imgmeta i.imgcitation'))
  img=get(src,here/'ref'/(n+'.jpg'),1.235)
  if not img:continue
  db.add(code);records.append(e)
  dataset.write_text(json.dumps(records,indent=2))
  print(n,code,e['date'],e['desc'][:53],flush=True)
  for link in soup.select('a[title][href*="Display/"]'):
   caption=link.get('title','')
   if 'sutro bath' not in caption.lower():continue
   path=urljoin(url,link['href'])
   if not re.fullmatch(r'https://opensfhistory.org/Display/(?:wnp[^/]{1,20}/)?wnp[^/]{1,36}\.jpg',path):continue
   if path.split('/')[-1] in db or not related(caption):continue
   followups[path]=caption
  follow.write_text(json.dumps(linked(followups,db),indent=2))
if __name__=='__main__':collect()
