"""Stereo contact details from the diver's hands, feet and moving water.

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
rng=np.random.default_rng(194964)
mix=root/'hydraulics'/'cache'/'skim'/'sound'
def read(path):
 y,rate=sf.read(path,dtype='int32',always_2d=True)
 assert rate==S and y.shape==(60*S,2)
 return y>>8
def transfer(out,x,gain):
 out.mkdir(exist_ok=True,parents=True)
 t=np.arange(60*S)/2000.+1.
 wt=(smooth(t,390.,410.)*smooth(t,505.,478.)+smooth(t,540.,568.)*smooth(t,651.,613.))[:,None]
 x=(wt*x*db(gain)).astype('f')
 k=np.rint(2**23*x).astype('i')
 mask=(t<390.)|((t>505.)&(t<540.))|(t>651.)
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
   for u,v in [(416.,419.),(419.,425.),(443.,448.),(451.,456.),(457.,465.),(585.,593.),(595.,602.)]:
    m=(t>u)&(t<v)
    print('Local RMS',u,'to',v,np.round([level(rms(x[m])),level(rms(audio[m]))],2))
 assert np.array_equal(result[0],result[1]+result[2])
 print('All samples outside the two shots match. Stems add up exactly.')
def track():
 near=Hall('Breaking the surface')
 deep=Hall('In the water alongside the swimmer')
 data=np.load(root/'cypress'/'surface.npz')
 frames=data['f'];labels=list(data['names'])
 b=np.load(root/'cypress'/'caps.npz')
 hull=np.load(root/'cypress'/'solid.npz')['p']
 # The stroke archive starts below the surface. Read the earlier
 # contact times directly from the animated solid boundaries.
 for n,(part,j) in enumerate([('Lead fingertips',16),('Second fingertips',9),('Entry at the head',5),('Near foot',12),('Far foot',19)]):
  cloud0=hull[:57]
  bones=b['joints'][:57]
  members=np.linalg.norm(cloud0-bones[:,j,None],axis=-1)<(.223 if j in (9,16) else .188)
  if j in (9,16):
   members&=np.linalg.norm(cloud0-bones[:,25-j,None],axis=-1)>np.linalg.norm(cloud0-bones[:,j,None],axis=-1)
  height=np.where(members,cloud0[:,:,2],19.)
  node=height.argmin(axis=1);low=height.min(axis=1)
  i=int(np.flatnonzero(low<0)[0])
  f0=np.interp(0.,low[[i,i-1]],b['f'][[i,i-1]])
  if j==5:f0=float(b['f'][np.flatnonzero(bones[:,j,2]<0)[0]])-.283
  if j in (12,19):
   high=np.where(members,cloud0[:,:,2],-19.).max(axis=1)
   i=int(np.flatnonzero(high<0)[0])
   f0=np.interp(0.,high[[i,i-1]],b['f'][[i,i-1]])
  t=ramp(samples(.26))
  pos=np.r_[cloud0[i,node[i],:2],0.]
  band=1.11 if n<2 else .613 if n==2 else 1.22
  y=(noise(rng,.26,268*band,1797*band)*puff(t,.012,.005,.034)+
     noise(rng,.26,1827*band,8451*band)*puff(t,.018,.011,.043,.386)+
     noise(rng,.26,158*band,642*band)*puff(t,.028,.013,.055,.414))
  print('Early',part,'at frame',round(float(f0),3),pos.round(3))
  near.place((f0-1.)/24.-.011,pos,envelope(ripple(rng,y,slow=.314,hi=133.),.005,.047),
    [-36.91,-39.6,-34.96,-42.1,-42.56][n],tag=part,width=.26,reflections=4,send=.39,dt=.039)
 f=frames
 # Time and radiation source obtained separately for each contact.
 for part in ['Tip.L','Tip.R','Crown','Heel.L high','Heel.R high','Hand.L','Hand.R','Foot.R']:
  if part not in labels:continue
  position=data['new'][:,labels.index(part)]
  velocity=data['new_material_vel'][:,labels.index(part)]
  h=position[:,2]
  events=np.flatnonzero(np.diff(h<0))
  for i in events:
   u=-h[i]/(h[i+1]-h[i])
   when=(f[i]+.25*u-1.)/24.
   here=position[i]+u*(position[i+1]-position[i])
   v=velocity[i]+u*(velocity[i+1]-velocity[i])
   speed=np.linalg.norm(v)
   frac=min(1.,abs(v[2])/7.)
   assert when>18.2
   if part in ('Hand.R','Hand.L','Foot.R','Crown'):
    # Fine bubbles are carried along the wake in the first quarter second.
    movement=CubicSpline((f-1.)/24.,position,axis=0,bc_type='natural')
    pos=lambda t:here*.527+.473*movement(t)
    leaving=bool(v[2]>0.)
    rad=.00162+.000257*speed
    tone=cloud(rng,.366,97 if leaving else 278,rad,.081,.819,True)
    duration=.372;t=ramp(samples(duration))
    z=noise(rng,duration,91.,773.)*puff(t,.027,.018,.103)
    z+=noise(rng,duration,828.,2337.)*puff(t,.021,.013,.039,.53)
    add(tone,0.,pan(at_peak(envelope(z,.009,.09),-8.67),.01))
    gain=-42.82 if leaving else -38.54
    deep.place(when-.011,pos,hp(tone,97.,2),gain,tag=part+' at the surface',medium='water',width=.38,send=.46,dt=.059)
   print(part,'frame',round(when*24.+1.,3),'speed',round(speed,2),here.round(3),flush=True)
 # The ropes take strain asynchronously and straighten again at release.
 for i,(release,s) in enumerate(((595.679,1),(596.622,-1))):
  a=(release-1.)/24.
  anchor=(20.95,62.43-s*.391,7.13)
  loop=(20.53,62.43-s*.304,2.452)
  near.place(a-.314-.069*i,anchor,creak(rng),-36.1-1.76*i,tag='Beam load',width=.07,reflections=4,send=.38)
  duration=.194;t=ramp(samples(duration))
  w=noise(rng,duration,149.,1714.)*puff(t,.015,.006,.026)
  w+=.81*noise(rng,duration,2078.,7389.)*puff(t,.032,.012,.021)
  w+=1.46*np.sin(2*np.pi*(419+74*i)*t)*puff(t,.018,.0021,.016)
  near.place(a-.016,loop,envelope(w,.004,.046),-35.65-.92*i,tag='Wet grip',dt=.029,reflections=4,send=.47)
 near.print();deep.print()
 final=stereo()
 for i,(x,y) in enumerate([(16.,21.5),(22.,28.)]):
  a=slice(samples(x),samples(y));dur=y-x
  r=near.send[a]
  tail=reverb(r,'baths',duration=dur,seed=1477+i)
  tail+=.29*reverb(r,'dome',duration=dur,seed=1148+i)
  final[a]=hp(near.direct[a]+1.21*near.early[a]+.857*tail,72.,2)
  if not i:
   pocket=deep.direct[a]+reverb(deep.send[a],'below',duration=dur,seed=725)
   t=x+ramp(len(pocket));w=wet(t)[:,None]
   final[a]=lp(final[a],552.,2)*w*.092+final[a]*np.sqrt(1.-w)
   final[a]+=hp(lp(pocket,3486.,2),65.,2)*np.sqrt(w)
 return final
if __name__=='__main__':
 x=track()
 transfer(here/'sound',x,float(sys.argv[1]) if len(sys.argv)>1 else 0.)
