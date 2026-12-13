import requests,hashlib,sys,json,os
from pathlib import Path
from bs4 import BeautifulSoup as BS
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
out=Path(__file__).resolve().parent/'src'
def get(url):
 r=requests.get(url,timeout=35,headers={'User-Agent':'Sutro Baths archival animation / sound research'})
 r.raise_for_status();return r
def retrieve(k):
 try:
  if k in ['hall','children']:
   n='Indoor_swimming_pool_'+k+'.ogg';h=hashlib.md5(n.encode()).hexdigest()
   p=out/n
   if not p.exists():p.write_bytes(get('https://upload.wikimedia.org/wikipedia/commons/'+h[0]+'/'+h[:2]+'/'+n).content)
   print(k,p.stat().st_size,flush=True)
  elif k=='samples':
   url='https://api.github.com/repos/sgossner/VSCO-2-CE/git/trees/master?recursive=1'
   p=out/'vsco.json'
   if not p.exists():p.write_bytes(get(url).content)
   print('VSCO tree',len(json.loads(p.read_text())['tree']))
  else:
   url='https://opengameart.org/content/'+k
   r=get(url);(out/(k+'.html')).write_bytes(r.content)
   doc=BS(r.text,'html.parser')
   files=[(n.get_text().strip(),urljoin(url,n['href'])) for n in doc.select('a[href]') if 'sites/default/files/' in n['href'] and not n['href'].endswith(('.png','.jpg','.svg'))]
   print(k,[(n.get('alt'),n.get('title')) for n in doc.select('img') if 'cc0' in str(n).lower()],files[:8])
 except Exception as e:print(k,e)
if __name__=='__main__':
 with ThreadPoolExecutor(5) as ex:list(ex.map(retrieve,sys.argv[1:]))
