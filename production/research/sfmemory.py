"""Read the public collection pages and preserve source URLs; no copied photographs in the index."""
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import os,requests,json,time,re,sys
p=Path(__file__).resolve().parent
data=p/'html'/'memory'
data.mkdir(exist_ok=True)
base='https://sfmemory.org/'
def page(name,url):
 path=data/(name+'.html')
 if path.exists():html=path.read_bytes()
 else:
  res=requests.get(url,timeout=(9,52))
  if res.status_code!=200 or not res.content:
   print(name,res.status_code,len(res.content),flush=True);return None
  html=res.content
  if b'<h' not in html.lower():print('Empty page',name);return None
  path.write_bytes(html)
 return BeautifulSoup(html,'html.parser')
def collection(name,url):
 try:s=page(name,url)
 except Exception as e:print(name,type(e));return
 if not s:return
 print(name,s.title.string,len(s.select('a[href]')),len(s.select('img[src]')))
 brief=[a for a in s.select('a[href]') if 'sutro bath' in a.get_text(strip=True).lower()]
 print('Sutro references',len(brief))
 if brief:print(str(brief[0])[:274],str(brief[0].parent)[:486])
if __name__=='__main__':
 collection('Crow',base+'Gallery/Sam_Crow_Negatives')
 collection('GaarCard',base+'Display/sfm001-02164')
