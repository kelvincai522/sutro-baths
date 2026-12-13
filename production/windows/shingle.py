"""Replace conspicuous repeats with different fitted scans at the south causeway."""
from pathlib import Path
import bpy,numpy as np
import stonewall as sw
from hashlib import sha256
LOCATION=Path(__file__).resolve().parents[1]/'riprap'/'replace.npz'
CHANGE='South causeway • fitted neighbours'
def assignment():
 return dict(np.load(LOCATION))
def apply(sc):
 a=assignment()
 J=a['idx']
 item=sc.objects[sw.FIELD]
 assert CHANGE not in item
 before=sw.pack._field(item.data)
 assert 9681 in J and 9684 not in J
 assert len(np.unique(J))==len(J) and max(J)<item[sw.FIRST]
 assert before[1][9681]==before[1][9684]==44
 assert np.array_equal(before[1][J],a['current'])
 names=['loc','new','scale','rot']
 previous=tuple(t.copy() for t in before)
 for k,key in enumerate(names):before[k][J]=a[key]
 sw.pack._write(item.data,before)
 item[CHANGE]=sha256(LOCATION.read_bytes()).hexdigest()
 item['Pairs • south wall']=len(J)
 item.update_tag()
 for sent,actual in zip(before,sw.pack._field(item.data)):assert np.array_equal(sent,actual)
 return verify(sc)
def verify(sc):
 a=assignment()
 item=sc.objects[sw.FIELD]
 assert item[CHANGE]==sha256(LOCATION.read_bytes()).hexdigest()
 J=a['idx']
 assert item['Pairs • south wall']==len(J)
 p,i,s,r=sw.pack._field(item.data)
 for data,key in zip((p,i,s,r),('loc','new','scale','rot')):
  assert np.array_equal(data[J],a[key])
 def source(num):
  return list(bpy.data.collections[sw.SCANS].objects)[num].name.split(' • ')[1][:-2]
 assert all(source(x)!=source(y) for x,y in zip(a['new'],a['current']))
 assert i[9684]==44 and source(i[9684])!=source(i[9681])
 assert np.isfinite(p).all() and np.min(s[J])>0.
 return len(J),source(i[9684]),source(i[9681])
