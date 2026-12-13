from pathlib import Path
import numpy as np,sys,json
from spraylook import oldsrc,old
src=oldsrc()
w={'np':np}
q=Path('spindrift.py').read_text()
exec('START_FADE=563.\n'+q[q.index('class Entrainment'):q.index('class Landings')],w)
rng=np.random.default_rng(130062+787);rng.uniform(.7,1.2,len(src))
b=w['Entrainment'](rng)
for key in sys.argv[1:]:
 rs=json.loads(Path('impact/banks',key,'report.json').read_text())
 for f in range(417,473):
  fb=np.load('geometry/spray/detail_dive/skin%04d.npz'%(f-1))['bub']
  tail=min(1.,(473-f)*.128);r=fb[:,6]*.786*tail
  b.advance(fb[:,:3],fb[:,3:6],r,f,tail,1.)
  if f%5==0 or f==434 or f==454:
   a=np.pi*np.sum(r*r);v=old(src,f)
   b0=np.sum(v[:,6]**2)*np.pi*tail*tail
   _,_,_,_,tot,r1,*rest=rs[str(f)]
   print('%d | air %.4f -> %.4f | spray %.4f -> %.4f | ellipsoids %d -> %d'%(f,a,r1,b0,tot-r1,(r>.00172).sum()+(v[:,6]*tail>.00172).sum(),(np.load('impact/banks/'+key+'/%04d.npz'%f)['grains'][:,6]>.00172).sum()))
