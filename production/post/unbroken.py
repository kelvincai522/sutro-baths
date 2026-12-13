"""Audit the edit and the temporal neighbors, including the boundaries of the optical insert."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
from transfer import verify
from exposures import master,rolls
import json,os,sys
ROOT=Path(__file__).resolve().parents[1]
base=ROOT/'digital'
@lru_cache(None)
def look(layer,f):
 p=base/layer/('%04d.json'%f)
 if not p.is_file():return None
 d,_=verify(f,p.with_suffix('.gbr'),check=False)
 assert master(f,d['src'],d['samples'])
 assert d['src_bytes']==(ROOT/'frames'/d['src']/f'{f:04}.exr').stat().st_size
 if layer=='H':
  assert d['grade']=='Prism' and d['eotf']=='PQ'
 else:
  assert d['grade']=='T'
 return d
def first(i):return 'water' if 522<=i<=551 else 'F'
def audit(f,layers):
 grade=look('G',f)
 if not grade:return
 src=first(f)
 a=look(src,f)
 assert a['crc']==grade['before_hash'],(f,'wrong optical source',src)
 assert grade['src']==a['src']
 if grade['temporal']:
  assert 1<f<1440 and not 446<=f<=530
  support=[first(j) for j in [f-1,f,f+1]]
  assert support==grade['based_on']
  assert grade['adjacent']==[look(first(j),j)['crc'] for j in [f-1,f+1]],(f,grade['src'],'wrong temporal support')
  assert grade['bound']<=3.81
 else:assert grade['crc']==a['crc'] and grade['based_on']==[src]
 layers['G'][f]=grade
 if 'H' not in layers:return
 hi=look('H',f)
 if not hi:return
 assert hi['before_hash']==grade['crc'] and hi['optical']==src and hi['src']==grade['src']
 assert abs(hi['temporal']-grade['temporal'])<.00002
 layers['H'][f]=hi
if __name__=='__main__':
 layers={'G':{}}
 if '--sdr' not in sys.argv:layers['H']={}
 def run():
  for f in range(1,1441):audit(f,layers)
 run()
 summary={}
 for label,x in layers.items():
  assert len(set(z['crc'] for z in x.values()))==len(x)
  hist=Counter(z['src'] for z in x.values())
  d={'frames':len(x),'optical':sum(first(f)=='water' for f in x),'by_take':dict(hist)}
  print(label,d,flush=True)
  summary[label]=d
  if 'final' in sys.argv:
   assert set(x)==set(range(1,1441))
   assert d['optical']==30
   assert hist==Counter({'Pond':72,'Curl':2,'Amber':11,'Dawn':64,'Alder':427,'Delta':864}),hist
 if 'final' in sys.argv:
  assert all(look('F',i) for i in range(1,1441))
  (ROOT/'logs'/'unbroken.json').write_text(json.dumps(summary,indent=2)+'\n')
