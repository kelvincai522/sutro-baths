import json
from pathlib import Path
import collections
tree=json.load(open('sound/src/vsco.json'))['tree']
items=[p['path'] for p in tree if p['path'].lower().endswith('.wav')]
d=collections.defaultdict(list)
for it in items:d[str(Path(it).parent)].append(it)
if __name__=='__main__':
 for i,(k,v) in enumerate(d.items()):print(i,k,len(v),Path(v[0]).name)
