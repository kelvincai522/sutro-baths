"""Check source identity and Cycles sampling limits before either master can be made."""
from pathlib import Path
from functools import lru_cache
import json
@lru_cache
def rolls():
 e=Path(__file__).resolve().parents[1]/'edit'/'exposures.json'
 d=json.loads(e.read_text())
 items={}
 for name,start,end,cap in d['camera']:
  assert 0<start<=end<=1440 and 56<=cap<=256
  for f in range(start,end+1):
   assert (name,f) not in items
   items[name,f]=cap
 assert len(items)>=1440
 cut={}
 for name,start,end in d['master']:
  for f in range(start,end+1):
   assert f not in cut
   cut[f]=(name,items[name,f])
 assert len(cut)==1440
 return items,cut
def negative(f,name,cap):
 assert rolls()[0][name,f]==cap,(name,f,cap)
 return True
def master(f,name,cap):
 assert rolls()[1][f]==(name,cap),(f,name,cap)
 return True
