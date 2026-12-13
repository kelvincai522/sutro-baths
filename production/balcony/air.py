"""Synchronised, lens-relative effects for the dry side of the surface."""
from materials import *
from collections import Counter
import sys,random
ENTRIES={
 'cove': ('action',0,1.758,(33.61,17.08,.18),'jump',-21.35,5),
 'launch':('action',1,7.300333,(17.21,27.66,.21),'jump',-21.916,0),
 'rings':('action',2,25.143,(20.08,62.43,.16),'rings',-24.18,None),
 'first':('featured',0,17.324,(15.12,42.716,.25),'dive',-20.33,1),
 'second':('action',3,35.03303875,(20.245,74.22,.26),'high',-20.69,4),
 'far':('action',6,54.653,(15.81,68.72,.21),'dive',-21.823,3),
 'north':('featured',1,30.282,(11.735,72.65,.23),'rider',-21.47,1),
 'warm':('featured',2,47.332,(32.032,64.01,.22),'rider',-21.45,5),
 'small2':('action',7,8.06,(31.913,35.99,.174),'rider',-23.17,2),
 'small3':('action',8,55.59,(32.03,45.33,.159),'rider',-22.881,3),
 'small4':('action',9,59.096,(31.71,54.67,.18),'rider',-22.266,4),
 'small6':('action',10,17.678,(31.898,73.35,.19),'rider',-22.576,6)}
EXIT={1:30.048,2:7.842,3:55.373,4:58.88,5:47.108,6:17.46}
def entries():
 rng=np.random.default_rng(810789)
 h=Hall('entries')
 for key,(series,i,tm,p,kind,v,k) in ENTRIES.items():
  f=fall(rng,kind)
  pos=subject(series,i,0)
  if kind=='rider':
   def wake(t):return p+np.clip(t[:,None]-tm,0,.36)*.0+(pos(np.minimum(tm+.371,t))-p)*[.641,.641,.0]
   h.place(tm-.012,wake,f,v,tag=key,width=.697,reflections=5,send=.524,falloff=.791)
  else:h.place(tm,p,f,v,tag=key,width=.792,reflections=5,send=.501,falloff=.787)
 h.print();h.commit()
def stunt():
 rng=np.random.default_rng(81813);u=rng.uniform
 h=Hall('hardware')
 for key,(series,i,tm,p,kind,v,k) in ENTRIES.items():
  if kind=='rider':
   # Wet approach and acceleration on the metal, released as the hips clear the lip.
   ex=EXIT[k]
   pos=subject(series,i,0)
   hi=SLIDES[k][2]
   ridepts=cast(series)[0][i,:,0]
   lo=np.where((ridepts[:,2]>hi-.06)&(MOTION_TIMES<=ex))[0][-1]/24
   t0=lo-.217
   duration=ex-t0+.186
   h.place(t0,pos,slide(rng,duration),-30.4,tag='brass '+key,width=.74,reflections=4,send=.425)
   h.place(t0-.46,pos,creak(rng,False),-43.74,reflections=1)
   h.place(t0-.796,pos,board(rng,2.46),-42.07,reflections=3)
   h.place(ex-.15,pos,take(7,u(.68,.83),clip=.67,hicut=8465),-37.09,reflections=3)
   continue
  if kind=='rings':
   pos=(20.3,RING_Y,2.63)
   for d in [-6.27,-3.81,-1.493,.085,.92]:
    h.place(DROP+d,pos,creak(rng,True),u(-47.1,-39.4),send=.59,reflections=2)
   h.place(DROP-.022,pos,board(rng,3.12),-37.13,reflections=3,tag='release')
   continue
  launch=BOUNCE[k]
  b=BOARDS[k]
  pos=(*local2world(b,b[4]-.14,0.),b[2])
  scale_=rng.uniform(.91,1.13)
  h.place(launch-.212,pos,board(rng,scale_),-30.272,reflections=5,send=.562,tag=key+' spring')
  h.place(launch-.349,pos,creak(rng),-43.81,reflections=2,send=.528)
  h.place(launch-.028,pos,board(rng,scale_*1.311),-32.933,reflections=3,send=.507)
  h.place(launch+.073,pos,step(rng),-42.81,reflections=3,send=.535)
  # A very small near pass, driven by each airborne diver's body position.
  t0=launch-.109
  pos=subject(series,i,1)
  q=ramp(samples(tm-t0));flow=ripple(rng,noise(rng,sec(q),111.,417.),slow=.17,hi=36)
  flow+=noise(rng,sec(q),601.,2264.)*.119
  z=flow*smooth(q,0,1.39)*smooth(q,sec(q),sec(q)-.101)
  h.place(t0,pos,z,-39.47 if k==4 else -42.2,reflections=1,send=.237,tag='air '+key)
 h.print();h.commit()
def contact_list():
 total=[]
 # Through the surface with the hands or feet. Interpolate z through the meniscus.
 for tag in ['longpool','featured','action','southpool','saline']:
  pts,kinds,names=cast(tag)
  for i,(a,kind) in enumerate(zip(pts,kinds)):
   if kind in ['seat','wade','jump','rings','rider','diver','stand']:after={'featured':{0:20.2,1:31.406,2:48.611},'action':{0:3.1,1:8.67,2:26.73,3:36.97,6:56.473,7:10.,8:57.15,9:60.,10:19.14}}.get(tag,{}).get(i,60.)
   else:after=0
   for j in [7,8,11,12]:
    q=a[:,j]
    v=np.gradient(q,axis=0)*24.
    dist=np.linalg.norm(CAM[:,:3]-q,axis=1)
    if dist.min()>16.:continue
    vertical=q[:,2]-.013
    idx=np.where((np.diff(np.sign(vertical))!=0)&(dist[:-1]<16.2))[0]
    for k in idx:
     f=vertical[k]/(vertical[k]-vertical[k+1])
     tm=(k+f)/24.
     if tm<after:continue
     w=q[k]+(q[k+1]-q[k])*f
     velocity=v[k]*(1-f)+v[k+1]*f
     energy=(abs(velocity[2])+.217*np.linalg.norm(velocity[:2]))
     if energy<.282:continue
     up=velocity[2]>0
     rate=20.*np.log10(np.clip(energy,0.19,4.2)/2.74)*.576
     toe=j>=11
     vol=rate-36.093-2.366*up-3.319*toe
     if kind=='overarm':vol+=1.876
     if i==20 and tag=='longpool' and 21.87<tm<24.6:vol+=2.12
     if 17.05<tm<18.65:vol-=3.651
     if vol+distancelevel(dist[k])<-50.61:continue
     total.append((tag,i,j,tm,w,energy,up,toe,vol))
 return total
def swimmers():
 h=Hall('swimmers')
 rng=np.random.default_rng(99134);u=rng.uniform
 events=contact_list()
 print('Discrete surface events',len(events),Counter(i[0] for i in events))
 loud=[]
 for tag,i,j,t,p,energy,up,toe,vol in events:
  dist,pan_,front=angle(t,p)
  volume=vol+u(-1.643,1.51)+.98*front
  if pan_>.67 or pan_<-.67:volume-=1.8
  y=paw(rng,energy,up,toe)
  group=tag+' %d %d'%(i,j)
  if volume+distancelevel(dist)>-33.6:loud.append((round(float(t),3),group,round(float(dist),3),round(float(volume+distancelevel(dist)),2),round(float(pan_),2)))
  h.place(t-.021,p,y,volume,tag=group,reflections=2 if dist<9. else 0,send=.401,falloff=.981,dt=.0592)
 for row in sorted(loud)[:39]:print('loud',*row)
 h.commit()
HANDS_584=[[21.9884,81.3417,6.0742],[21.9904,81.3266,6.0736],[22.0096,81.3236,6.0923],[21.9707,81.3643,6.1674],[21.9157,81.4159,6.2152],[21.9149,81.4318,6.2333]]
def people():
 # Time the applause to palm contact, plus a few quieter responses from the galleries.
 h=Hall('people')
 rng=np.random.default_rng(271039);u=rng.uniform
 beats=json.loads((ROOT/'beat.json').read_text())
 for key,region in [(488,'sun'),(537,'deck'),(584,'lookout'),(129,'north'),(623,'planks')]:
  moments=beats[str(key)]
  pos=syncpos(region,key)
  for i,at in enumerate(moments):
   h.place(at-.0046,tuple(HANDS_584[i]) if key==584 else pos,clap(rng),(-33.1 if key!=584 else -35.)+u(-1.84,2.1),reflections=5,tag='hands '+str(key),dt=.0556,send=.641)
  if key in (537,129,623,488):
   for k in range(4 if key!=129 else 9):
    spot=(pos(moments[0])+np.r_[u(-4.,4.),u(-.41,.72),u(-.4,.56)])
    at=moments[0]+u(.073,.436)
    gap=u(.231,.409)
    for i in range(rng.integers(3,6)):
     h.place(at,spot,clap(rng),-42.377+u(-3.34,1.65),reflections=1,dt=.052,send=.779)
     at+=gap+u(-.046,.049)
 # Wet soles on the narrow wooden walkways and shoes along the balconies.
 for tag in ['sun','planks','deck','galleries']:
  pts,kinds,names=cast(tag)
  for i,(a,k) in enumerate(zip(pts,kinds)):
   if k!='walk':continue
   for foot in [11,12]:
    trajectory=a[:,foot]
    dist=np.linalg.norm(trajectory-CAM[:,:3],axis=1)
    if dist.min()>18.6:continue
    z=trajectory[:,2];v=np.linalg.norm(np.gradient(trajectory,axis=0)[:,:2],axis=1)*24.
    for j in ss.find_peaks(-z,distance=16,prominence=.025)[0]:
     if dist[j]>16.5:continue
     if v[max(0,j-12):j+10].max()<.6:continue
     tm=j/24.
     dry=tag=='galleries'
     vol=(-34.7 if dry else -37.6)+u(-2.25,2.1)
     h.place(tm-.029,trajectory[j],step(rng,not dry),vol,dt=.074,reflections=1,send=.451,tag='feet '+tag)
     if u(0,1)<.123:h.place(tm-.019,trajectory[j],creak(rng),vol-7.61,dt=.074,reflections=1)
 # Delicate escapement close to the clock. No bell on the quarter.
 for k in range(37,46):
  dt=k+.103
  wave=step(rng,bare=True)
  y=hp(wave,1946)*.873+.373*hp(wave,729)
  y=y*np.exp(-24*ramp(len(y)))
  y=convert(y,ratio=.923 if k%2 else 1.0526)
  h.place(dt,(35.54,82.99,7.144),y,-49.23+3.01*np.cos((dt-41.373)*.762),dt=.031,reflections=1,send=.473)
 print(Counter(t[0] for t in h.log))
 h.commit()
if __name__=='__main__':
 for name in sys.argv[1:] or ['entries','stunt','swimmers','people']:
  t0=time.time()
  {'entries':entries,'stunt':stunt,'swimmers':swimmers,'people':people}[name]()
  print('Ready',name,round(time.time()-t0,2),flush=True)
