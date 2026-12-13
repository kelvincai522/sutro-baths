import soundfile as sf,numpy as np,sys
from pathlib import Path
d=Path(sys.argv[1])
def take(q):
 x,s=sf.read(d/(q+'.wav'),dtype='int32')
 assert s==48000 and x.shape[1]==2
 return x.astype(np.int64)>>8
a=take('An-afternoon-at-Sutro-Baths')
b=take('Water-and-gallery')
c=take('Sutro-Baths-stereo');n=48000*60
e=take('blender-full')
assert n==len(a)==len(b)==len(c) and np.array_equal(c,a+b)
assert n<=len(e)<=n+256
diff=c-e[:n]
print('Whole print',n,'samples, end pad',len(e)-n,'Max difference',int(abs(diff).max()),'of 2^23. RMS',np.mean(diff**2)**.5)
assert abs(diff).max()<=1
