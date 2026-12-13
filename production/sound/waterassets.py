from rack import *
from levels import spectra

def describe(files):
 print('Filename               s  Chan RMS    Peak  first pk  tail pct    octave dB vs rms, 32 to 22kHz')
 for p in files:
  x=load(p);s=spectra(x);r=level(rms(x));peak=np.max(abs(x))
  pwr=(x**2).sum(1)
  cumulative=np.cumsum(pwr,dtype='d')
  ix=np.searchsorted(cumulative,cumulative[-1]*np.array([.004,.5,.999]))/S
  print('%-21s%5.2f %d %6.1f %5.1f %5.3f%5.3f%5.3f'%(p.name,len(x)/S,x.shape[1],r,level(peak),*ix),np.clip(s-r,-80.,0.).round(0).astype(int))
if __name__=='__main__':
 describe([TRACKS/'pool.wav']+sorted(SRC.glob('splash*wav'))+[p for p in sorted((SRC/'water').glob('*.ogg')) if not p.name.startswith('slime')])
