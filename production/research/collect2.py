from adjacent import *
from PIL import Image
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
import os,io
href='https://cliffhouseproject.com/environs/sutrobaths/'
urls.update({
'cross':href+'blueprints/blueprints.htm',
'build':href+'construction/construction.htm',
'booklet':urljoin(urls['cliff'],'../../../photos/koch/Sutro%20Baths%20booklet/booklet.htm'),
'photos':"https://digitalsf.org/search?ln=en&p=Sutro%20Baths",
'photos2':"https://calisphere.org/search/?q=%22Sutro+Baths%22",
'NY':"https://digitalcollections.nypl.org/items/510d47e0-423f-a3d9-e040-e00a18064a99"})
def readpage(k):
 try:
  s=page(k)
  print(k,' '.join(s.stripped_strings)[:48],len(s.select('img')),len(s.select('a[href]')),len(s.select('a[name]')),flush=True)
 except Exception as e:print(k,str(e)[:122],flush=True)
def records(k):
 s=page(k);t=[]
 for j,im in enumerate(s.select('img')):
  a=im.find_parent('a')
  c=urljoin(urls[k],im.get('src',''))
  u=urljoin(urls[k],a['href']) if a and a.has_attr('href') else c
  between=im.next_siblings
  label=' '.join(' '.join(im.find_all_next(string=True,limit=25)).split())
  t.append(dict(site=k,j=j,src=c,large=u,page=urls[k],label=label[:300]))
 return t
if __name__=='__main__':
 with ThreadPoolExecutor(3) as ex:list(ex.map(readpage,['photos','photos2','NY','build','cross','booklet']))
