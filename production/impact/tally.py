"""Compare like-for-like contact charges through both solves."""
from pathlib import Path
import numpy as np,sys,json,zlib
for src in ('silk','pearl'):
 root=Path('data/'+src+'_dive')
 info=json.loads((root/'domain.json').read_text());dx=info['dx'];nx,ny,_=info['shape'];z=info['sw']
 fs=[];ps=[]
 for row in Path('impact/'+src+'-fluid.txt').read_text().splitlines():
  if 'rho' in row:ps.append(float(row.split('rho ')[1].split()[0]))
 for f in range(412,473):
  p=root/f'{f:04d}.v'
  a=np.frombuffer(zlib.decompress(p.read_bytes()),'u1').reshape((5,-1,ny,nx))[0]
  hot=(a>=255)
  fs.append([np.sum(hot),np.sum(hot[z+5:]),np.sum(hot[z-6:z+5]),np.sum(hot[:z-6]),np.sum(a[z+6:]>18)])
 rows=np.array(fs)
 print(src,'peak rho',max(ps),'median',np.median(ps),'peak clipped, aloft, surface, below, spray',np.max(rows,axis=0),'mean',np.round(rows.mean(axis=0),2),flush=True)
 np.savetxt('impact/'+src+'-counts.csv',rows,fmt='%d')
