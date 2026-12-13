import numpy as np
d=np.load('pummel/gripsnew.npz')
for k in ['new','old']:
 try:a=np.load('pummel/grips'+k+'.npz')
 except:continue
 x=a['g'];sel=(a['f']>=570)&(a['f']<=600)
 print(k,'worst',x[sel,0].min(),x[sel,4].min(),x[sel,2].max(),x[sel,6].max())
for i,(f,r) in enumerate(zip(d['f'],d['g'])):
 if f>=594 and f<=598.5 and f*4%1==0 or f in (570.,535.):
  print(f,np.rint(r).astype(int))
