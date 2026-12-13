from rack import *
from scipy.signal import find_peaks
P=ROOT/'surf'
for f in sorted(P.iterdir()):
 if f.suffix not in ['.flac','.mp3']:continue
 a=load(f);x=a.mean(1)
 mf=np.array([rms(x[i:i+4800]) for i in range(0,len(a),4800)])
 u=(level(mf)-level(mf.max())).round().astype(int)
 power=lambda s:level(rms(s))-level(rms(x))
 print(f.name,a.shape,round(len(a)/S,2),'dBFS %.1f'%(level(rms(x))), 'bass,mid,top',np.round([power(fn(x,h,5)) for fn,h in ((lp,140),(hp,1900),(hp,5000))],1),'max',u.argmax()*.1)
 print(''.join('⋅,˒╴▂░▄▒▋▉'[max(0,9+min(0,round(v/3.8)))] for v in u),u[::6])
 z=np.sum(abs(np.fft.rfft(x.reshape(-1,2400),axis=1)),axis=0) if len(x)%2400==0 else abs(np.fft.rfft(x[:48000]))
 print('Top',np.argsort(z)[::-1][:4]*(20 if len(z)==1201 else 1))
