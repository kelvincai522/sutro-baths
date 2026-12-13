"""Check links listed alongside the archive plates. Do not mirror full images."""
from portfolio2 import *
from PIL import ImageFile
skip={'cliff':[4,24,89,90],'build':[4,8,16],'booklet':[0]}
def items():
 return [row for k in skip for row in records(k) if row['j'] not in skip[k]]
f=D/'supp-ledger.json'
def run():
 tab=json.loads(f.read_text()) if f.exists() else {}
 ss=requests.Session()
 ss.headers.update({'User-Agent':'Sutro Baths historical reconstruction, visual research'})
 for row in items():
  key=row['site']+'%02d'%row['j']
  src=row['large']
  if key in tab and tab[key].get('ok'):continue
  if row['src']==src:
   file=DD/(key+'.jpg')
   tab[key]=dict(ok=file.exists(),url=src,size=list(Image.open(file).size))
   continue
  v=dict(url=src,ok=False)
  try:
   with ss.get(src,stream=True,timeout=18) as r:
    r.raise_for_status()
    v.update(url=r.url,mime=r.headers.get('Content-Type',''))
    if 'image/' in v['mime']:
     probe=ImageFile.Parser()
     for chunk in r.iter_content(2048):
      probe.feed(chunk)
      if probe.image:
       v.update(ok=True,size=list(probe.image.size))
       break
    elif src.endswith('.htm'):
     v.update(ok=len(BS(r.content,'html.parser').select('img'))>0)
    if not v['ok']:print(key,'unrecognized',v['mime'],flush=True)
  except Exception as e:print('skip',key,str(e)[:96],flush=True)
  tab[key]=v
  f.write_text(json.dumps(tab,indent=2,ensure_ascii=False))
  sleep(.693)
 print('Verified',len([k for k in tab if tab[k]['ok']]),'of',len(items()),flush=True)
if __name__=='__main__':run()
