import numpy as np,json,zlib,sys
from pathlib import Path
for src in sys.argv[1:2]:
 root=Path('data/'+src+'_dive')
 info=json.loads((root/'domain.json').read_text());dx=info['dx'];nx,ny,_=info['shape'];z=info['sw']
 for f in map(int,sys.argv[2:]) if len(sys.argv)>2 else (419,420,423,425,432,433,434,437,442,448,456,457,462,465,470):
  p=root/f'{f:04d}.v'
  if not p.exists():continue
  a=np.frombuffer(zlib.decompress(p.read_bytes()),'u1').reshape((5,-1,ny,nx))
  k=a[0]>=255
  j=np.transpose(np.nonzero(k)); q=j[:,::-1]*dx+[info['x0'],info['y0'],-z*dx]
  vel=np.hypot(np.hypot(*a[2:4].view('i1')[:,k]),a[4].view('i1')[k])/11
  live=a[0][z+16:]>15
  print(src,f,'full',len(q),'litres',round(len(q)*1e3*dx**3,3),'z > %.2f:'%(16*dx),int(np.sum(live)),'bad in air',int(sum(q[:,2]>.1)),'maxV',round(float(vel.max(initial=0)),2),'loc',q.mean(axis=0).round(2) if len(q) else [])
