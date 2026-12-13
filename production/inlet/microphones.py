"""Stereo contact details from the first two jumps, three pairs of hands and moving water.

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
mix=root/'impact'/'sound'
def read(path):
 y,rate=sf.read(path,dtype='int32',always_2d=True)
 assert rate==S and y.shape==(60*S,2)
 return y>>8
def transfer(out,x,gain):
 out.mkdir(exist_ok=True,parents=True)
 t=np.arange(60*S)/2000.+1.
 wt=(smooth(t,1.,5.5)*smooth(t,230.875,211.))[:,None]
 x=(wt*x*db(gain)).astype('f')
 k=np.rint(2**23*x).astype('i')
 mask=(t>=231.)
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
   for u,v in [(8.,18.),(19.,33.),(42.,47.),(47.,55.),(64.,67.),(175.,181.),(181.,185.),(200.,208.)]:
    m=(t>u)&(t<v)
    print('Local RMS',u,'to',v,np.round([level(rms(x[m])),level(rms(audio[m]))],2))
 assert np.array_equal(result[0],result[1]+result[2])
 print('All samples outside the opening match. Stems add up exactly.')
def splash(event,when,point,velocity,level0,duration=.345,base=1.,front=.022):
 # A soft fast edge over an impact, then droplets and entrained bubbles.
 speed=min(np.linalg.norm(velocity),10.)
 up=velocity[2]>0.
 bright=base*min(1.11,1.082-.045*speed)*rng.uniform(.94,1.08)
 t=ramp(samples(duration))
 tail=min(.095,duration*.252)
 lo=noise(rng,duration,103.*bright,447.*bright)*puff(t,front+.008,.017,tail,.422)
 body=noise(rng,duration,451*bright,2320*bright)*puff(t,front,.008,.76*tail,.657)
 edge=noise(rng,duration,2164*bright,8681*bright)*puff(t,front+.003,.010,.556*tail,.226+.014*speed)
 run=noise(rng,duration,610*bright,3851*bright)*puff(t,front+.072,.034,.831*tail,.145)
 y=at_peak(ripple(rng,lo+body+edge+run,slow=.427,hi=124.),-7.4,.052)
 area=.00081*(1.+.265*speed)
 cloud0=cloud(rng,duration,int(41.+speed*17.),area,.106,.751,False)
 mono=.61*cloud0[:,0]+.39*cloud0[:,1]
 y+=at_peak(mono,-23.82 if up else -22.43,.048)
 y=envelope(hp(y,109.,2),.005,.064)
 pos=np.array(point,dtype='d')
 pos[2]=.063
 t0=when-front
 def follow(t):
  d=np.minimum(t-t0,.17)
  offset=d[:,None]*np.array([velocity[0]*.383,velocity[1]*.383,0.])
  return pos+offset
 db0=level0+float(np.clip(1.98*np.log2(max(.28,speed/1.37)),-2.,1.6))
 near.place(t0,follow,y,db0,tag=event,width=.28,reflections=6,send=.46,dt=.046)
 print(event,'frame',round(when*24.+1.,3),'speed',round(speed,2),'xyz',np.round(point,3),flush=True)
def crossing(event,t,p,vel,slot,db0,**k):
 i=slot
 w=p[i,2]/(p[i,2]-p[i+1,2])
 assert -.0001<=w<1.00001
 when=((1.-w)*t[i]+w*t[i+1]-1.)/24.
 loc=(1.-w)*p[i]+w*p[i+1]
 rate=(1.-w)*vel[i]+w*vel[i+1]
 splash(event,when,loc,rate,db0,**k)
def hands():
 data=np.load(root/'ebb'/'contact.npz')
 t=data['f']
 for k,s in [(293,'R'),(294,'L'),(288,'L')]:
  a=data['ids'].tolist().index(k)
  b=data['names'].tolist().index('Hand.'+s+' high')
  p=data['new'][a,:,b]
  vel=data['new_material_vel'][a,:,b]
  times=np.flatnonzero(((p[:,2]<0.)[:-1]!=(p[:,2]<0)[1:])&(t[:-1]<64.))
  assert len(times)==2,(k,t[times])
  for j,i in enumerate(times):
   crossing(str(k)+(' lift' if j==0 else ' return'),t,p,vel,i,-40.38 if j==0 else -37.89,duration=.276,base=1.174,front=.029)
def jumps():
 for k in ['cove','launch']:
  data=np.load(here/(k+'_solid.npz'))
  t,pose,body=data['f'],data['joints'],data['p']
  low=body[:,:,2].min(axis=1)
  times=np.flatnonzero(np.diff(low<0.))
  i=int(times[0]);w=low[i]/(low[i]-low[i+1])
  when=((1.-w)*t[i]+w*t[i+1]-1.)/24.
  first=body[i,:,2].argmin()
  pos=body[i,first]*(1.-w)+body[i+1,first]*w
  vel=(body[i+1,first]-body[i,first])*(24./(t[i+1]-t[i]))
  # Existing full-level microphone covers the main entry. This keeps only
  # a light snap at the toe and the spray from each wrist and the head.
  splash(k+' toe',when,pos,vel,-37.032,.236,1.57,.011)
  for part,j,db0 in [(' left',9,-39.06),(' right',16,-38.613),(' crown',5,-37.756)]:
   p=pose[:,j]
   v=np.gradient(p,t/24.,axis=0)
   a=np.flatnonzero(np.diff(p[:,2]<0))
   for slot in a:
    if t[slot]>211:continue
    out=v[slot,2]>0.
    crossing(k+part+(' up' if out else ''),t,p,v,slot,db0-(.61 if out else 0.),duration=.436 if out else .286,base=.929 if j==5 else 1.317,front=.027 if out else .018)
def track():
 global near
 near=Hall('Early swimmers')
 hands()
 jumps()
 near.print()
 final=stereo()
 a=slice(0,samples(10.));dur=10.
 tail=reverb(near.send[a],'baths',duration=dur,seed=9765)
 tail+=.32*reverb(near.send[a],'dome',duration=dur,seed=147356)
 final[a]=hp(near.direct[a]+1.17*near.early[a]+.876*tail,68.,2)
 return final
if __name__=='__main__':
 x=track()
 transfer(here/'sound',x,float(sys.argv[1]) if len(sys.argv)>1 else 0.)
