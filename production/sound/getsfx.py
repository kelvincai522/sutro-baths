from harvest import *
import zipfile,io,re
def getpack(html):
 doc=BS(html.read_bytes(),'html.parser')
 licences=set(x.get('href') for x in doc.select('a[href]') if 'creativecommons.org' in x.get('href',''))
 print(html.stem,[v.get_text(' ',strip=True)[:150] for v in doc.select('.field-name-field-art-tags, .field-name-field-art-licenses, .field-name-field-license, .field-name-field-art-credits, .field-name-body, .username')][:6],licences,flush=True)
 if not any(('zero' in x or 'cc0' in x) for x in licences):return
 files=[(n.get_text().strip(),urljoin('https://opengameart.org',n['href'])) for n in doc.select('a[href]') if 'sites/default/files/' in n['href'] and n['href'].endswith(('.wav','.ogg','.zip'))]
 for n,url in files:
  p=out/Path(url).name
  if 'splash' not in str(p) and 'crowd' not in str(p):continue
  if not p.exists():p.write_bytes(get(url).content)
  if p.suffix=='.zip':
   zf=zipfile.ZipFile(p)
   (out/'water').mkdir(exist_ok=True)
   for n in zf.namelist():
    if n.lower().endswith(('.wav','.ogg','.flac')):
     (out/'water'/Path(n).name).write_bytes(zf.read(n))
  print(p.name,p.stat().st_size,flush=True)
with ThreadPoolExecutor(3) as ex:list(ex.map(getpack,out.glob('*.html')))
