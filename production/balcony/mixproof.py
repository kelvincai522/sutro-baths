import sys
from rack import *
p=TRACKS/'locked'
a=readtrack('locked/Sutro-Baths-stereo')
b=readtrack('locked/blender-'+sys.argv[1])
print('A',a.shape,'B',b.shape)
info('blender mix',b)
for t in [0.,1.3,18.61,19.32,21.92,32.,46.,56.]:
 i=samples(t);j=i+43321
 x,y=a[i:j,0],b[i:j,0];lag=ss.correlation_lags(len(x),len(y))[np.argmax(ss.correlate(x,y))]
 print('%6.3f'%t,lag,'corr',round(float(np.corrcoef(x,y)[1,0]),6))
n=min(len(a),len(b));diff=b[:n]-a[:n]
print('Residual level dB',level(rms(diff)),level(float(abs(diff).max())))
