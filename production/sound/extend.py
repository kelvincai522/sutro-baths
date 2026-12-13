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
for i,ver in [(34,1),(52,1),(2,2),(36,3),(50,2),(55,2),(54,1),(85,1),(83,1)]:
 for n in list(d.values())[i]:
  if '_v'+str(ver) not in n:continue
  if i in [34,52] and not n.lower().endswith('rr1.wav'):continue
  choose.append(n)
print(len(choose),'more samples',sum(meta[n]['size'] for n in choose)//1000000,'MB',flush=True)
with ThreadPoolExecutor(5) as ex:list(ex.map(retrieve,choose))
print('done',flush=True)
