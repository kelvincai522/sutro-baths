from library import *
from harvest import *
import re,time
from urllib.parse import quote
meta={k['path']:k for k in tree}
def retrieve(n):
 rec=meta[n]
 path=out/'VSCO'/n
 def ok(b):return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==rec['sha']
 if path.is_file() and ok(path.read_bytes()):return
 for try0 in range(4):
  try:
   q=get('https://raw.githubusercontent.com/sgossner/VSCO-2-CE/master/'+quote(n)).content
   assert ok(q)
   path.parent.mkdir(exist_ok=True,parents=True);path.write_bytes(q);return
  except Exception as e:time.sleep(1+1.6*try0);msg=str(e)
 print(n,'issue',msg,flush=True)
choose=[]
for i in [2,28,36,37,38,41,50,55,56,61,71,86,89,92]:
 for j,n in enumerate(list(d.values())[i]):
  if i in [56,61] and not ('_pp_' in n or j==4):continue
  if i==71 and not ('_roll' in n and 'mal' in n):continue
  if i in [2,36,37,41,50,55,86,89,92] and '_v1' not in n:continue
  choose.append(n)
print('select',len(choose),'MB',round(sum(meta[n]['size'] for n in choose)/1.e6),flush=True)
with ThreadPoolExecutor(5) as ex:list(ex.map(retrieve,choose))
print('done',flush=True)
