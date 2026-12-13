"""Stereo contact details from the last two slides, heels and moving water.

The master is already loudness matched. These local additions leave all
other times and the entire score unchanged. Positions are world metres.
"""
from pathlib import Path
import sys,os
from hashlib import sha256
import numpy as np
from scipy.ndimage import gaussian_filter1d as blur
here=Path(__file__).resolve().parent
root=here.parent
sys.path.insert(0,str(root/'balcony'))
from printsound import *
from materials import noise,cloud,puff,creak,bubble,ripple
from acoustics import Hall
from submerged import wet,restriction
from scipy.interpolate import CubicSpline
rng=np.random.default_rng(181965)
mix=root/'inlet'/'sound'
def read(path):
 y,rate=sf.read(path,dtype='int32',always_2d=True)
 assert rate==S and y.shape==(60*S,2)
 return y>>8
def transfer(out,x,gain):
 out.mkdir(exist_ok=True,parents=True)
 t=np.arange(60*S)/2000.+1.
 wt=sum(smooth(t,d+655.,d+666.)*smooth(t,d+778.,d+743.) for d in (409,608))
 mask=wt==0
 x=(wt[:,None]*x*db(gain)).astype('f')
 k=np.rint(2**23*x).astype('i')
 result=[]
 for i,(name,title,kind) in enumerate([('Sutro-Baths-stereo','Sutro Baths','Stereo master'),
    ('An-afternoon-at-Sutro-Baths','An afternoon at Sutro Baths','Original score'),
    ('Water-and-gallery','Water and gallery','Effects and ambience')]):
  base=mix/(name+'.wav')
  src=read(base)
  z=src+k if i!=1 else src
  assert abs(z).max()<2**23-1
  assert np.array_equal(z[mask],src[mask])
  dst=out/base.name
  if i!=1:
   sf.write(dst,(z<<8),S,subtype='PCM_24')
   mark(dst,title,kind)
  else:dst.write_bytes(base.read_bytes())
  assert np.array_equal(read(dst),z)
  result.append(z)
  audio=z.astype('f')*(2.**-23)
  info(title,audio)
  print('True peak',level(peak_levels(audio).max(axis=0)),sha256(dst.read_bytes()).hexdigest(),flush=True)
  if i==0:
   assert abs(pyln.Meter(S).integrated_loudness(audio)+16.71)<.158 and peak_levels(audio).max()<db(-1.9)
   assert abs(np.diff(audio,axis=0)).max()<.45
  if i==2:
   for u,v in [(1099.,1104.),(1117.,1126.),(1131.,1137.),(1292.,1300.),(1306.,1318.),(1321.,1328.),(1329.,1338.)]:
    m=(t>u)&(t<v)
    print('Local RMS',u,'to',v,np.round([level(rms(x[m])),level(rms(audio[m]))],2))
 assert np.array_equal(result[0],result[1]+result[2])
 print('All samples outside the two final runs match. Stems add up exactly.')

if __name__=='__main__':
 path=here/'cache'
 label=sys.argv[1]
 src=[np.load(path/(label+str(k))/'wettrack.npy') for k in (83,449)]
 assert not np.any(np.abs(src[0]*src[1])>0.)
 transfer(path/(label+'-sound'),sum(src),float(sys.argv[2]) if len(sys.argv)>2 else 1.186)
