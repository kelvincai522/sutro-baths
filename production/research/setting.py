"""Review public related-catalog entries for pre-demolition exterior evidence.
The companion offers links only. Keep the courtesy copies in the working research folder.
"""
from enrich import *
def review():
 previous=json.loads((here/'west-dates.json').read_text())+json.loads((here/'inside.json').read_text())
 seen={it['record'].split('/')[-1] for it in previous}
 src=json.loads((here/'west-extra.json').read_text())
 choices={i:t for i,t in enumerate([(k,v) for k,v in src.items() if k.split('/')[-1] not in seen],1)}
 assert len(choices)==44
 ledger=here/'setting.json'
 work=here/'setting';work.mkdir(exist_ok=True)
 records=[]
 for i,(url,info) in choices.items():
  if i in [24,26,27,35,37,39,41,43]:continue
  k='T%02d'%i
  file=url.split('/')[-1];code=file[:-4]
  if file in seen:continue
  assert url.startswith('https://opensfhistory.org/Display/')
  data=get(url,here/'html'/(file+'.html'),1.65)
  if not data:continue
  soup=BS(data,'html.parser')
  el=soup.select_one('a[download][href*="Download/"]')
  if el is None:continue
  target=urljoin(url,el['href'])
  if not target.startswith('https://opensfhistory.org/Download/'):continue
  text=lambda t:' '.join(soup.select_one(t).stripped_strings).strip() if soup.select_one(t) else ''
  date=text('.imgmeta h2 span.sub')
  rec=dict(no=k,source='Western Neighborhoods Project',title=text('.imgtitle'),url=target,record=url,credit=code,credit_line=text('.imgmeta i.imgcitation'),desc=text('.imgmeta div.sub'),date=date)
  if date[:4].isdigit() and int(date[:4])>1966:continue
  jpg=get(target,work/(k+'.jpg'),1.65)
  if jpg:
   with Image.open(io.BytesIO(jpg)) as image:image.verify()
   records.append(rec);seen.add(file)
   ledger.write_text(json.dumps(records,indent=2,ensure_ascii=False))
  print(k,code,date,rec['desc'][:63],flush=True)
if __name__=='__main__':review()
