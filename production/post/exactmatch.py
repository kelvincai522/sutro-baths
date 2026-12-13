import os,sys
from sealook import *
def compare(a,b,name=''):
 print(a.name,b.name,name)
 x=read(a);y=read(b)
 assert x.shape==y.shape
 print('match',np.array_equal(x,y),'rms lin',np.sqrt(np.mean((x-y)**2)),'p999 ae',np.percentile(abs(x-y),99.9))
 if np.array_equal(x,y):return
 # Pixel differences resulting from non-deterministic traversal and minute floating point differences.
 q=colored(x);r=colored(y)
 d=q-r
 print('RMS 8bpc',np.sqrt(np.mean(d*d))*255.,'MAE 8bpc',abs(d).mean()*255.,'abs percentiles',np.percentile(abs(d)*255.,[50,90,99,99.9,99.99,100.]))
 write(ROOT/'previews'/('match-'+name+'.jpg'),resize(np.concatenate([q,r,np.clip(abs(d)*7.,0.,1.)],0),1024),95)
if __name__=='__main__':
 for folder in ['UHD','speed']:
  compare(ROOT/'frames'/folder/'0052.exr',ROOT/'frames'/'qualitymatch'/'0052.exr',folder)
