"""Replace the perspective across the revised upper-board camera move.
Use a short, matched fade between the two high-resolution mix prints.
The music is phase aligned. Outside that scene the samples are identical.
"""
from printsound import *
from hashlib import sha256
base=ROOT.parent/'sound'/'tracks'
old=base/'first-print'
dest=TRACKS/'locked'
dest.mkdir(exist_ok=True)
def take(p):
 y,rate=sf.read(p,dtype='int32',always_2d=True)
 assert y.shape==(60*S,2) and rate==S
 return y>>8
t=np.arange(S*60,dtype='d')/2000.+1.
def rampup(t,a,b):
 u=np.clip((t-a)/(b-a),.0,1.)
 return u**3*(10.-15.*u+6.*u**2)
weight=(rampup(t,748.,754.)*rampup(t,949.,937.))[:,None]
pairs=[('Sutro-Baths-stereo','Sutro Baths','Stereo master'),('An-afternoon-at-Sutro-Baths','An afternoon at Sutro Baths','Original score'),('Water-and-gallery','Water and gallery','Effects and ambience')]
results=[]
for i,(key,title,kind) in enumerate(pairs):
 name=key+'.wav'
 x=take(old/name)
 y=take(FOLDER/name)
 alpha=np.rint((y-x)*weight).astype(np.int32)
 z=x+alpha if i<2 else results[0]-results[1]
 assert np.all(z[t<748]==x[t<748]) and np.all(z[t>=949]==x[t>=949])
 assert np.all(z[(t>=754)&(t<937)]==y[(t>=754)&(t<937)])
 assert np.max(abs(z))<2**23
 w=dest/name
 sf.write(w,(z<<8),S,subtype='PCM_24')
 mark(w,title,kind)
 assert np.array_equal(take(w),z)
 results.append(z)
 audio=z.astype('f')*(2.**-23)
 info(title,audio)
 print('cue',i,'dBTP',level(peak_levels(audio).max(axis=0)),sha256(w.read_bytes()).hexdigest())
 assert np.max(abs(np.diff(audio,axis=0)))<.45
 if i==0:
  measured=pyln.Meter(S).integrated_loudness(audio)
  assert abs(measured+16.71)<.16 and peak_levels(audio).max()<db(-1.9)
assert np.array_equal(results[0],results[1]+results[2])
print('The stems sum exactly in 24-bit, the samples before 748 and after 948 agree with the unaltered print.')
