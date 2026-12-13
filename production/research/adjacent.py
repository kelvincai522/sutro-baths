from pathlib import Path
import re,json,requests
from urllib.parse import urljoin,urlparse,unquote
from bs4 import BeautifulSoup as BS
from time import sleep
D=Path(__file__).parent.resolve()
H=D/'html'
urls={'cliff': 'https://cliffhouseproject.com/environs/sutrobaths/interior/interior.htm', 'hunt': 'https://www.huntington.org/collections/lib-p16003coll4-5649', 'safr': 'https://npgallery.nps.gov/SAFR/AssetDetail/25f145e6-7b0b-4558-832b-b19cbb6fb1fc'}
def get(url,path):
 if path.is_file():return path.read_bytes()
 r=requests.get(url,timeout=16,headers={'User-Agent':'Sutro Baths historical reconstruction, visual research'})
 r.raise_for_status()
 path.write_bytes(r.content)
 return r.content
def page(k):
 return BS(get(urls[k],H/(k+'.html')),'html.parser')
if __name__=='__main__':
 for k,url in urls.items():
  try:
   s=page(k)
   print(k,s.title.get_text()[:66].strip(),len(s.find_all('img')),len(s.select('a[href]')),len(s.select('a[name]')))
   if k=='cliff':
    print([str(a).replace('\n',' ')[:212] for a in s.find_all('a')[:8]])
    print('TR',len(s.find_all('tr')),'tables',len(s.find_all('table')))
   elif k=='safr':print(' '.join(s.stripped_strings)[0:420])
   elif k=='hunt':print([str(a)[:162] for a in s.select('img') if '5649' in str(a)])
   else:print([str(a)[:115] for a in s.select('a[href*="wnp"]')[:3]])
  except Exception as e:print(k,str(e)[:175])
