from pathlib import Path
import numpy as np
P=Path('windows/ground/reef'); a=P/'sheet'
g=np.load(a/'grid.npz');x,y=g['x'],g['y']
for t,m in [(103,'A'),(263,'B')]:
 d=np.load(a/f'sea{t:+04d}.npy').astype(float)
 print(m)
 for top in ([-20,-30,-40,-50] if m=='A' else [10,20,30,40,55]):
  print(top,end=' ')
  for left in range(-70,-20,10):
   r=d[np.where((y>top-5)&(y<top+5))[0]][:,np.where((x>left-5)&(x<left+5))[0]]
   print('%+.1f %2u/%2u/%2u'%(r[...,0].mean(),*(r[:,:,1:].mean((0,1))*100).astype(int)),end='   ')
  print()
