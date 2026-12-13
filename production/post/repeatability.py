"""Look for optically visible differences in the same negative sampled at two rates."""
import sys,cv2
import numpy as np
from grade import Grade
cv2.setNumThreads(2)
def load(v,f):
 a=np.fromfile('digital/%s/%04d.gbr'%(v,f),'<u2').reshape(3,2160,3840)
 return np.einsum('i,ihw->hw',np.array([.7152,.0722,.2126],dtype='f')/65535,np.float32(a))
s=Grade('Exposure','TrialRate','T')
s.setup()
for x in sys.argv[1:]:
 f=int(x);assert s.process(f)
 a=load('F',f);b=load('TrialRate',f)
 for key,section in [('full',np.s_[:,:]),('water',np.s_[1600:,750:3100]),('railing',np.s_[890:1600,2000:])]:
    x,y=a[section],b[section]
    d=x-y;rms=(d*d).mean()**.5
    g=lambda x:cv2.GaussianBlur(x,(9,9),1.88)
    high=lambda x:cv2.Laplacian(x,cv2.CV_32F)
    print('CHECK',f,key,'dB',round(float(-20*np.log10(rms)),2),'RMS',round(float(255*rms),3),'RMS 1.88',round(float(255*g(d).std()),3),'99%',round(float(255*np.quantile(np.abs(d),.99)),2),'edges',float(high(y).std()/high(x).std()),flush=True)
