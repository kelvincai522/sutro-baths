from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,requests,time
d=Path('assets/mh')
tree=json.load(open(d/'files.json'))['tree']
keys='head-rectangular head-square head-round head-oval head-age-incr head-fat-incr head-diamond head-triangular mouth-angles-up mouth-angles-down eyebrows-angle-up eyebrows-angle-down eyebrows-trans-up eyebrows-trans-down mouth-dimples-in mouth-laugh-lines-in'.split()
for k in 'l-cheek-bones r-cheek-bones l-cheek-volume r-cheek-volume mouth-scale-horiz nose-scale-horiz nose-scale-depth nose-volume chin-width chin-height chin-prominent mouth-upperlip-height mouth-lowerlip-height'.split():keys.extend((k+'-incr',k+'-decr'))
def f(k):
 path=next(n['path'] for n in tree if n['path'].endswith('/'+k+'.target'))
 output=d/(k+'.target')
 if output.exists():return
 for trial in range(4):
  try:
   r=requests.get('https://raw.githubusercontent.com/makehumancommunity/makehuman/master/'+path,timeout=15)
   r.raise_for_status()
   output.write_bytes(r.content);break
  except Exception as exc:print('Retry',k,exc);time.sleep(.4)
print(len(keys))
with ThreadPoolExecutor(7) as t:list(t.map(f,keys))
