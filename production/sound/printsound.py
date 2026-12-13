"""Tone, trim and lock the two 24-bit stems to the already mastered print."""
import sys,struct,zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'post'))
from mastering import *
from cues import marks
FOLDER=TRACKS/'edit'
FOLDER.mkdir(exist_ok=True)
# Relative levels are printed. Each source carries the exact same gain profile.
def submix(a):
 b=a.copy()
 l=lp(a[:,0]-a[:,1],74.,2)*.243
 b[:,0]-=l;b[:,1]+=l
 return hp(b,26.,2)
def print_stems():
 a,b=compose('scored2',split=True)
 mix=readtrack("mix2")
 y=submix(a+b)
 fx=submix(a);msc=submix(b)
 meter=pyln.Meter(S)
 target=-16.713
 pre=db(target-meter.integrated_loudness(y))
 y*=pre
 g=reduce_spikes(y,-4.923,.449,.096,.017,True,gain_only=True)
 y*=g
 post=db(target-meter.integrated_loudness(y))
 y*=post
 print('gain dB',level(pre),level(post),'max diff after transfer',np.max(abs(y-mix)),'residual dB',level(rms(y-mix)))
 assert abs(y-mix).max()<1.1e-6
 for s in (fx,msc):s*=pre;s*=g;s*=post
 residual=fx+msc-mix
 print('prequant separation rms residual',level(rms(residual)),level(np.max(abs(residual))))
 assert rms(residual)<1.e-7
 # Sum to exactly the dithered 24-bit master, including soft fades.
 rng=np.random.default_rng(17614)
 def dither(a):
  b=np.asarray(a,dtype='d')*(2**23)
  c=np.rint(b+(rng.random(b.shape)-rng.random(b.shape))).astype(np.int32)
  return c
 final=dither(mix)
 m=dither(msc)
 pair=[('Sutro-Baths-stereo','Sutro Baths',final),('Water-and-gallery','Water and gallery',final-m),('An-afternoon-at-Sutro-Baths','An afternoon at Sutro Baths',m)]
 r=[]
 for i,(key,n,v) in enumerate(pair):
  assert abs(v).max()<2**23
  p=FOLDER/(key+'.wav')
  sf.write(p,(v<<8).astype('i'),S,subtype='PCM_24')
  mark(p,n,['Stereo master','Effects and ambience','Original score'][i])
  b,rate=sf.read(p,dtype='int32',always_2d=True)
  assert rate==48000 and b.shape==(60*48000,2)
  assert np.array_equal(v,b>>8)
  audio=b.astype('f')*(2.**-31)
  print(key,'pk dBTP',level(peak_levels(audio).max(0)))
  info(n,audio)
  r.append(b>>8)
 assert np.array_equal(r[0],r[1]+r[2])
 print('Verified 24-bit null with the two unscaled stems and marks at',[(v+1,t) for v,t in marks])
def chunk(tag,d):
 return struct.pack('<4sI',tag,len(d))+d+b'\0'*(len(d)%2)
def mark(p,name,kind):
 def text(s):return s.encode('ascii')+b'\0'
 def fixed(s,n):return s.encode('ascii')[:n].ljust(n,b'\0')
 # Broadcast-WAVE time reference is zero. 2,000 samples correspond to one camera frame.
 bext=(fixed(name+' / '+kind+' / Sutro Baths, San Francisco, ca. 1900',256)+fixed('Sutro Baths',32)+fixed('SUTRO2026'+str((zlib.crc32(text(name))&0xffffffff)),32)+fixed('2026-12-12',10)+fixed('00:00:00',8)+struct.pack('<QH',0,1)+b'\0'*254+text('A=PCM,F=48000,W=24,M=stereo,T=Digital mix\r\n'))
 assert len(bext)>602
 info=chunk(b'LIST',b'INFO'+chunk(b'INAM',text(name))+chunk(b'IPRD',text('Sutro Baths'))+chunk(b'ICMT',text(kind+'. Frame 1 at sample 0. 24 fps.')))
 table=b'';lab=b''
 for i,(f,n) in enumerate(marks,1):
  s=f*2000
  table+=struct.pack('<II4sIII',i,s,b'data',0,0,s)
  lab+=chunk(b'labl',struct.pack('<I',i)+text(n))
 meta=chunk(b'bext',bext)+info+chunk(b'cue ',struct.pack('<I',len(marks))+table)+chunk(b'LIST',b'adtl'+lab)
 data=p.read_bytes()
 assert data[:4]==b'RIFF' and data[8:16]==b'WAVEfmt '
 end=20+int.from_bytes(data[16:20],'little')
 # Insert ahead of the audio.
 p.write_bytes(data[:4]+struct.pack('<I',len(data)+len(meta)-8)+data[8:end]+meta+data[end:])
if __name__=='__main__':print_stems()
