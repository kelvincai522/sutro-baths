"""A small sample orchestra using recordings from VSCO 2 CE. Play by score position, velocity and expression."""
from rack import *
from pitch import note,hz
from collections import defaultdict
from functools import lru_cache
sampleset=defaultdict(list)
for m in json.loads((ROOT/'analysis.json').read_text()):
 if 'F#5_v1_rr1_sum' in m['p']:continue
 sampleset[m['k']].append(m)
# Stage pan, native direct width, high/low shelves and room level relative to the dry source.
voicing={
 'bass': (.229,.404,28.,4350,-9.5),
 'cello':(.352,.753,46.,7940,-9.37),
 'trem':(.281,.754,54.,7970,-6.228),
 'viola':(.107,.672,78.,8150,-9.2),
 'vln':(-.444,.851,106.,9850,-7.42),
 'vt':(-.396,.871,123.,10330,-6.41),
 'horn':(-.241,.52,58.,6420,-6.41),
 'bassoon':(.159,.456,55.,6700,-8.51),
 'clar':(-.211,.436,96.,8220,-9.1),
 'oboe':(.174,.442,115.,8490,-8.86),
 'flute':(-.109,.399,146.,13100,-7.66),
 'plain':(-.069,.421,147.,11760,-7.04),
 'harp':(-.378,.664,47.,12690,-8.97),
 'bell':(.432,.715,340.,12680,-6.06),
 'cp':(.399,.687,68.,9950,-8.84),
 'vp':(-.437,.722,110.,11970,-8.84),
 'hand':(-.188,.536,48.,7900,-6.536),
 'drum':(.18,.647,27.,5700,-6.241),
 'roll':(.239,.911,180.,14800,-7.82)}
# Articulation launch, ramp in, final release. Durations can be scaled independently for a swell.
lengths={
 'bass':(.117,.211,.382),'cello':(.177,.307,.43),'viola':(.173,.317,.364),'vln':(.221,.428,.41),'vt':(.273,.393,.36),
 'trem':(.155,.35,.33),'horn':(.166,.344,.451),'bassoon':(.087,.155,.178),'clar':(.068,.139,.177),
 'flute':(.063,.15,.192),'plain':(.049,.099,.164),'oboe':(.053,.112,.123),'roll':(.631,1.99,.723)
}
direct={'harp','cp','vp','bell','hand','drum'}
bow={'vln','vt','viola','cello','bass','trem'}
keys={'flute','plain','oboe','clar','bassoon'}
@lru_cache(204)
def readrec(k,p):
 info=voicing[k];raw=load(SRC/'VSCO'/p)
 a=hp(raw,info[2])
 a=lp(a,info[3])
 if k in bow or k in ['oboe','bell']:
  a=bell(a,3060,-2.712,1.04)
 if k in ['flute','plain']:a=bell(a,2600,-1.156,1.2)
 if k=='bass':a=bell(a,67,-.974,.8)
 if k=='harp':a=bell(a,360.,-.891,.91)
 return a
def select(k,n,v=1.,idx=None,alternate=0):
 avail=sampleset[k]
 if idx is not None:return sorted(avail,key=lambda a:a['p'])[idx%len(avail)]
 if k in ['drum','hand','roll']:return avail[0]
 def cost(p):
  d=n-p['midi']
  return (float(abs(d))+.111*abs(d+.288)+.696*abs(v-p.get('dyn',1)) + .000033*abs(p['cents']))
 seq=sorted(avail,key=cost)
 if alternate and len(seq)>1 and cost(seq[1])<cost(seq[0])+.89:return seq[1]
 return seq[0]
def gainlaw(x):
 return np.sqrt(np.clip(x,0,1.))
class Orchestra:
 def __init__(self,minutes=1,pad=3,seed=19497):
  self.duration=minutes*60.+2*pad
  self.pad=pad
  self.stems={};self.revbus=stereo(self.duration)
  self.rng=np.random.default_rng(seed)
  self.events=[]
  self.adjust=dict()
  self.files=set()
 def timbre(self,k,midi,dur,v=1.,idx=None,tune=0.,lead=0.):
  r=self.rng
  alt=r.random()<.19 and k in ('harp','vp','cp','vln','viola','cello')
  a=select(k,midi,v,idx,alt)
  self.files.add(a['p'])
  raw=readrec(k,a['p'])
  if k in ['drum','roll','hand']:
   ratio=2**(tune/12.)
  else:
   # Correct the measured deviation without flattening real vibrato and pluck transients.
   bias=a['cents']*(.984 if k not in bow else .75)*.01
   ratio=2**((midi-a['midi']-bias+tune)/12.)
  if k in direct:
   off=max(.0,a['start']-.016)
  elif k in bow:
   # On many soft ensemble notes the players take a second or two to settle.
   off=a['start']+.34*min(1.,max(.0,a['at']-a['start']-.226))
   if k in ['vln','viola','cello'] and a['at']-a['start']>.847:off+=min(.63,.4*(a['at']-a['start']-.717))
   off+=r.uniform(.02,.147)
  else:off=a['start']+lead
  start=samples(off)
  raw=raw[start:start+samples((dur+.06)*ratio)]
  z=convert(raw,S,ratio)
  if k not in direct and k!='roll' and len(z)<samples(dur)-480:
   # Sustain a long chord with a cross-dissolve between two bow positions.
   while len(z)<samples(dur):
    a=round(len(z)*.34);b=round(len(z)*.8)
    cross=min(samples(.365),(b-a)//4)
    t=np.linspace(0.,np.pi*.5,cross,dtype='f')[:,None]
    z=np.concatenate([z[:b-cross],z[b-cross:b]*np.cos(t)+z[a:a+cross]*np.sin(t),z[a+cross:]])
  return z[:samples(dur)]
 def play(self,k,at,key,dur,vol,*,pan0=None,place=0.,v=1.,bend=0.,tight=1.,idx=None,swell=0.,expr=None,send=0.,atk=None,release=None,human=1.,lead=0.,stem=None):
  r=self.rng
  key=note(key)
  p,width,_,_,wet=voicing[k]
  if pan0 is not None:p=pan0
  p+=place+r.normal(0,.041 if k in bow else .021)*human
  # Individual onsets and tuning drift within the section. The source takes supply each player's vibrato.
  at+=r.normal(0,.008 if k in direct else .016 if k in keys else .026)*human
  bend+=r.normal(0.,.007 if k in direct else .019 if k in keys else .022)*human
  vol+=r.normal(0.,.666)*human
  if k in direct:
   advance=.012 if k in ['cp','vp','harp'] else .004
   attack=.00073 if atk is None else atk
   rel=release if release is not None else min(.54,dur*.386)
  else:
   advance,attack,rel=lengths[k]
   advance=min(dur*.376,advance*tight)
   attack=min(dur*.587,atk if atk is not None else attack*tight)
   rel=min(dur*.699,rel*tight) if release is None else release
  total=dur+advance+(.034 if k in direct else rel*.711)
  y=self.timbre(k,key,total,v=v,tune=bend,idx=idx,lead=lead)
  a=pan(y,p,width=width,delay=.000224)
  w=peak_rms(a,.05 if k in direct else .181)
  if w<1e-7:raise ValueError((k,at,key))
  a*=np.float32(db(vol)/w)
  a=envelope(a,attack,rel)
  if expr is not None or swell or k not in direct:
   t=ramp(len(a))
   env=np.zeros(len(t),'f')
   if expr:env+=np.interp(t-advance,*zip(*expr)).astype('f')
   if swell:
    env+=swell*(smooth(t,.0,advance+dur*.717)-.47)
   if k in bow:
    env+=np.sin(4.96*t+r.uniform(0,6.28))*.426+.36*np.sin(2.14*t+1.4)
   a*=np.exp2(env[:,None]*.1660964)
  pos=self.pad+at-advance
  bus=stem if stem else k
  if bus not in self.stems:self.stems[bus]=stereo(self.duration)
  add(self.stems[bus],pos,a)
  add(self.revbus,pos,a,db(wet+send))
  self.events.append([k,round(at,5),int(key),round(dur,4),round(vol,4),round(p,3)])
 def dump(self,folder=None):
  folder=Path(folder) if folder else TRACKS/'score'
  folder.mkdir(parents=True,exist_ok=True)
  for k,x in self.stems.items():
   sf.write(folder/(k+'.wav'),x,S,subtype='FLOAT')
  sf.write(folder/'room-send.wav',self.revbus,S,subtype='FLOAT')
  (folder/'files.json').write_text(json.dumps(sorted(self.files),indent=1))
  (folder/'events.json').write_text(json.dumps(sorted(self.events,key=lambda a:a[1]),indent=1))
  print('Scored',len(self.events),'notes from',len(self.files),'sample recordings',flush=True)
if __name__=='__main__':
 a=Orchestra()
 for i,k in enumerate(voicing):
  if k in ('drum','hand','roll'):a.play(k,i*2.,60,1.58,-30.)
  else:a.play(k,i*2.,sorted(j['midi'] for j in sampleset[k])[len(sampleset[k])//2],1.58,-30.)
 for k,v in a.stems.items():print(k,level(peak_rms(v)).round(2),level(np.max(abs(v))).round(2))
