"""Locate concert pitch, articulation start and usable sustain in the instrumental source recordings."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np, soundfile as sf
from scipy.ndimage import gaussian_filter1d
import re,json,sys
from pathlib import Path
from scipy.signal import find_peaks
ROOT=Path(__file__).resolve().parent
INST=ROOT/'src'/'VSCO'
folders={'Cello Section/pizzT':'cp','Violin Section/Pizz':'vp','Violin Section/Trem':'vt','Clarinet/susLong':'clar','Bassoon/vib':'bassoon','F Horn/sus':'horn','Percussion/Glock':'bell','Cello Section/susvib':'cello','Cello Section/trem':'trem','Strings/Harp':'harp',
'Solo Contrabass/SusNV':'bass','Viola Section/susvib':'viola','Violin Section/susVib':'vln','drums/bass':'drum','giant/hand':'hand','Cymbals/susp':'roll',
'Flute/expvib':'flute','Flute/susvib':'plain','Oboe/Vib':'oboe'}
def note(v):
 if isinstance(v,(int,float,np.integer)):return v
 i=re.fullmatch(r'([A-G])([b#]?)(-?[0-9])',v)
 return 12*(int(i[3])+1)+dict(zip('CDEFGAB',[0,2,4,5,7,9,11]))[i[1]]+{'b':-1,'#':1,'':0}[i[2]]
def hz(mid):return 440.*2.**((mid-69.)/12)
def detect(p,log=False):
 k=folders[p.parent.parent.name+'/'+p.parent.name]
 x,s=sf.read(p,dtype='float32',always_2d=True)
 n=len(x);t=n/s
 hop=int(.008*s)
 a=np.sqrt(np.mean(x[:n//hop*hop].reshape(-1,hop*2)**2,axis=1))
 a0=gaussian_filter1d(a,1.585)
 pk=float(max(a0));q=np.where(a0>pk*.046)[0]
 on=max(0,(q[0]-2)*hop/s)
 end=min((q[-1]+2)*hop/s,t)
 up=np.flatnonzero(a0>pk*.52)[0]*hop/s
 target=np.percentile(a0[q[0]:q[-1]+1],72)
 d=dict(k=k,p=str(p.relative_to(INST)),start=float(on),end=float(end),peak=pk,nominal=float(target),at=float(up),len=t)
 m=re.search(r'_([A-G]#?\d)',p.name)
 if not m:return d
 n0=note(m[1])
 struck=k in ['bell','harp','cp','vp']
 lo=on+(.017 if struck else .171)
 hi=min(end,lo+(2.12 if struck else 4.3))
 y=x[round(lo*s):round(hi*s)]
 nr=min(int(s*.95),len(y))
 N=131072
 w=np.hanning(nr).astype('f')
 aa=[]
 for b in range(0,len(y)-nr+1,nr//2):
  v=np.abs(np.fft.rfft(y[b:b+nr,:]*w[:,None],n=N,axis=0)).mean(axis=1)
  aa.append(v)
 g=np.mean(aa,axis=0)
 g[0]=1.e-6
 f=np.fft.rfftfreq(N,1/s)
 peaks=find_peaks(g,distance=14)[0]
 peaks=peaks[f[peaks]>20.]
 first=peaks[(-g[peaks]).argsort()][:5]
 if len(first)==0:return d
 opts=[]
 for octave in [0,1,-1,2]:
  exp=n0+12*octave
  fr=hz(exp)
  loc=np.zeros(161)
  grid=np.linspace(-.8,.8,len(loc))+exp
  for o in [1,2,3,4,5]:
   loc+=np.interp(hz(grid)*o,f,g)*[0,1,.55,.34,.23,.17][o]
  med=np.dot(grid,np.maximum(0.,loc/loc.max()-.168)**1.623)/sum(np.maximum(0.,loc/loc.max()-.168)**1.623)
  opts.append((float(loc.max()),float(med),exp))
 best=opts[0 if k=='harp' else 1]
 d['dyn']=int(re.search(r'_v([1-9])',p.name).group(1)) if re.search(r'_v([1-9])',p.name) else 1
 d.update(nom=n0,midi=int(best[2]),pitch=round(best[1],4),cents=round(100*(best[1]-best[2]),1),pk=[float(z) for z in f[first].round(1)])
 if log:print(k,m[1],best[2],d['cents'],d['pk'][:3],round(float(up),3),round(t,2))
 return d
if __name__=='__main__':
 items=[detect(p,True) for p in sorted(INST.rglob('*.wav'))]
 (ROOT/'analysis.json').write_text(json.dumps(items,indent=1))
