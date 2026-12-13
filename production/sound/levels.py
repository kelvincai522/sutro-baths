from rack import *
import sys
from scipy.signal import welch,stft
def spectra(y):
 f,p=welch(y,fs=S,nperseg=8192,axis=0)
 res=[]
 for flo,fhi in zip([0,32,63,125,250,500,1000,2000,4000,8000,12500],[32,63,125,250,500,1000,2000,4000,8000,12500,22000]):
  res.append(10.*np.log10(1.e-16+(f[1]-f[0])*p[(f>flo)&(f<=fhi)].sum(axis=0).mean()))
 return np.array(res)
def scan(name,parts=0):
 y=load(name)
 info(Path(name).name,y)
 s=spectra(y)
 print('octave levels     sub32    63    125    250    500    1k   2k   4k   8k    12.5k   HF')
 print('                  ',s.round(1))
 if parts:
  for i in range(0,len(y)-int(parts*S*.3),int(parts*S)):
   x=y[i:i+int(parts*S)]
   print('%5.2f    %6.1f'%(i/S,level(rms(x))),spectra(x).round(0).astype(int))
if __name__=='__main__':
 for path in sys.argv[2:]:scan(path,float(sys.argv[1]))
