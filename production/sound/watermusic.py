"""An Afternoon at Sutro Baths. An original score for the continuous camera.
The open fifth and suspended second pass between the harp, woodwinds and strings.
Four beats to a bar. The plunge spans bars 7 and 8. The clock appears in bar 14.
"""
from orchestra import *
from time import perf_counter
from collections import defaultdict
bt=.75
# Bass, cello, two inner parts, two higher parts. Chords are voiced for a small string section.
bars=[
 ('D2 A2 F#3 A3 E4 F#4',-1.5),
 ('D2 G2 B3 D4 F#4 A4',-1.4),
 ('B1 F#2 A3 D4 F#4 E5',-.2),
 ('A1 D3 A3 C#4 E4 F#4',-1.6),
 ('E2 B2 G3 D4 F#4 B4',-1.4),
 ('A1 E3 G3 D4 B4 E5',.27),
 ('B1 F#2 B3 D4 F#4 C#5',-6.3),
 ('A1 E3 F#3 A3 B4 E5',-5.1),
 ('G1 D3 B3 D4 A4 B4',-1.1),
 ('F#1 D3 A3 C#4 F#4 E5',-.87),
 ('E2 B2 G3 D4 F#4 B4',-.51),
 ('A1 E3 G3 D4 A4 E5',.32),
 ('D2 A2 F#3 A3 E4 A4',1.02),
 ('A1 F#2 A3 C#4 F#4 E5',-2.21),
 ('G1 D3 G3 B3 D4 A4',-1.57),
 ('F#1 D3 A3 D4 F#4 B4',-.87),
 ('E2 B2 G3 D4 F#4 E5',-.21),
 ('A1 E3 G3 D4 A4 E5',.63),
 ('D2 A2 F#3 B3 E4 F#4',1.29),
 ('D2 D3 F#3 A3 D4 E5',-.94)]
def tim(pos):
 # Rubato, with the larger gestures back on their marks.
 return pos*bt + .039*math.sin(pos*.785398)+.011*math.sin(pos*1.26)
def hit(i,b):return tim((i-1)*4+b)
def harmonies(a):
 r=a.rng
 # Bow arc and dynamic changes are independent even within a section.
 for j,(chord,dyn) in enumerate(bars):
  i=j+1;keys=chord.split()
  for k,(instrument,base) in enumerate([('bass',-31.),('cello',-32.6),('viola',-35.47),('viola',-39.4),('vln',-36.23),('vln',-38.5)]):
   if k==5 and i in (1,3,4,6,7,8,10,12,14,17,18,20):continue
   if k==3 and i in (5,6,7,9,11,12,15,16,17,18,19):continue
   if k==4 and i in (7,8,11):continue
   if k==2 and i in (13,14):instrument='cello'
   if k==2 and i in (5,11,17):instrument='trem'
   if k==4 and i in (6,12,16,18):instrument='vt'
   if k==0 and i in (7,8):dyn0=-3.1
   else:dyn0=dyn
   t=hit(i,0)
   v=2 if i in (12,13,17,18,19) and k in [2,3,4,5] else 3 if k==1 and i in (6,11,12,18,19) else 1
   vol=base+dyn0
   delay=r.uniform(-.054,.122)+.016*k
   length=hit(i+1,0)-t+r.uniform(-.106,.111)
   if i==1:delay-=.266-.036*k
   if i==6 and k>=2:length-=.24
   if i==7 and k>=2:delay+=.41
   if i==8 and k>=3:delay+=.174
   if i==11 and k==4:delay+=.38
   if i==20:
    length-=.754+.028*k
    vol-=.714
   going=1. if i not in (3,4,9,13,15,19,20) else -1.
   expr=[(-.36,-.66),(.52,-.422),(1.83,r.uniform(-1.,2.376)),(2.871,r.uniform(-2.,1.01))]
   a.play(instrument,t+delay,keys[k],length-delay,vol,v=v,place=.24 if k==5 else -.249 if k==3 else .0,expr=expr,swell=r.uniform(2.23,4.61)*going,tight=1.49 if i in (1,7,8,20) else 1.131 if k>1 else 1.,stem=instrument)
 # Inner voice movement over the suspensions.
 for i in (6,12,18):
  a.play('viola',hit(i,.127),'D4',1.286,-36.33)
  a.play('viola',hit(i,1.987),'C#4',1.43,-34.11,swell=-1.486)
 # Changing glints of bow hair at the waterline and the last rise.
 for t,f,d,v in [(1.19,'A4',3.26,-41.88),(12.417,'B4',1.974,-41.3),(15.266,'E5',2.71,-38.86),(21.091,'B4',2.8,-40.253),
                 (26.54,'E5',3.31,-39.42),(30.6,'E5',2.46,-42.097),(35.926,'A4',2.78,-42.16),(49.047,'E5',1.83,-39.412),
                 (51.16,'A5',2.91,-40.94),(54.063,'F#5',3.157,-39.41),(56.69,'E5',1.714,-40.8)]:
  a.play('vt',t,f,d,v,swell=6.214,tight=1.841,place=.248)
def plucked(a):
 # Harp changes from a scattered upward figure to a lightly rocking 3+3+2 pattern.
 harps=[
 'D3 A3 E4 F#4 A4 D5 E5 A4',
 'G2 D3 A3 B3 D4 F#4 B4 A4',
 'B2 F#3 A3 D4 E4 A4 F#4 D4',
 'A2 E3 A3 C#4 D4 F#4 E4 A3',
 'E3 B3 F#4 G4 B4 E5 F#5 B4',
 'A2 E3 G3 B3 D4 E4 A4 C#5',
 'B2 F#3 C#4 D4 E4 D4 F#4 A4',
 'A2 E3 B3 F#4 A4 E5 A5 F#5',
 'G2 D3 B3 D4 G4 A4 B4 D5',
 'F#2 A2 D3 E4 F#4 A4 C#5 A4',
 'E3 B3 F#4 G4 B4 D5 B4 F#4',
 'A2 E3 B3 D4 E4 A4 C#5 E5',
 'D3 A3 E4 F#4 B4 A4 E5 D5',
 'A2 F#3 C#4 E4 A4 C#5 B4 F#4',
 'G2 D3 A3 B3 D4 F#4 A4 G4',
 'F#2 A2 D3 F#3 B3 D4 A4 F#4',
 'E2 B2 G3 B3 D4 F#4 B4 E5',
 'A2 E3 G3 D4 E4 A4 C#5 E5',
 'D3 A3 E4 F#4 A4 B4 F#5 E5',
 'D2 A2 D3 A3 E4 F#4 A4 D5']
 for j,line in enumerate(harps):
  i=j+1;tones=line.split();dyn=bars[j][1]
  if i in (1,5,8,10,11,13,17,19):order=[(0,0,1.3),(.108,1,-1.3),(.208,2,-2.4),(.337,3,-1.94),(.66,4,.1),(1.49,5,1.34),(2.526,6,-2.31),(3.5,7,-4.14)]
  elif i in (2,6,9,12,14,15,16,18):order=[(0,0,.72),(.51,1,-2.),(.983,2,1.),(1.537,3,-1.7),(1.824,4,-3.71),(2.02,5,.1),(2.994,6,-1.96),(3.48,7,-3.6)]
  else:order=[(.041,0,.03),(.806,2,-3.7),(1.72,5,.549),(2.239,6,-2.68),(3.089,7,-3.53)]
  if i==7:order=[(.08,0,.395),(.162,1,.48),(.263,2,-3.1),(1.367,6,-2.12),(3.479,4,-3.523)]
  if i==8:order=[(1.3,0,-1.27),(1.482,1,-.98),(1.731,2,-1.56),(2.137,3,.118),(2.353,4,1.693),(2.514,5,-1.29),(2.729,6,-.638),(3.251,7,1.57)]
  if i==20:order=[(-.106,0,-1.),(0,1,-1.41),(.112,2,-1.8),(.256,3,-.31),(.409,4,-3.4),(.548,5,-1.12),(.721,6,-2.43),(.945,7,-2.263)]
  for b,n,w in order:
   pitch=note(tones[n])
   v=-33.561+w+dyn*.636
   if i in [1,3,8,9,14,15,20]:v+=1.685
   if i in [5,6,12]:v-=1.32
   if pitch>78:v-=2.15
   dur=min(4.37,max(1.05,hit(i+1,.304)-hit(i,b)))
   if i==20:dur=3.47
   a.play('harp',hit(i,b),pitch,dur,v,place=.246*(pitch-58.)/32.,send=1.72)
 # Scattered pizzicati in the galleries.
 for i,part in [(2,'G2 D3 B3'),(3,'B2 A3 F#3'),(4,'A2 D3 F#3'),(9,'G2 D3 G3'),(10,'F#2 A3 D3'),(11,'E2 B2 G3'),(14,'A2 F#3 E3'),(15,'G2 D3 A3'),(16,'F#2 A2 D3'),(17,'E2 B2 G3')]:
  for beat,p,c in zip([.016,1.511,3.07],part.split(),[-34.8,-38.54,-37.9]):a.play('cp',hit(i,beat),p,.782,c)
  for b,p in [(.722,part.split()[2]),(2.423,part.split()[1])]:a.play('vp',hit(i,b),note(p)+12,.62,-40.7)
 for t,p,v in [(.79,'A5',-43.2),(4.224,'F#5',-45.),(8.12,'E6',-48.1),(15.94,'B5',-46.574),(18.83,'F#5',-47.8),(21.654,'E6',-45.4),(24.07,'D6',-44.69),(33.875,'A5',-46.411),(39.817,'A5',-41.896),(40.95,'E6',-45.126),(42.111,'B5',-43.077),(48.85,'G5',-46.35),(53.974,'A5',-41.7),(57.742,'D6',-42.214)]:
  a.play('bell',t,p,2.817,v,send=4.821)
def voices(a):
 def line(k,i,notes,vol=-29.5,**kw):
  t0=4*(i-1)
  for b,p,len_,dvol in notes:
   dur=tim(t0+b+len_)-tim(t0+b)
   a.play(k,tim(t0+b),p,dur,vol+dvol,**kw)
 # A high unsupported note reaches for the second and falls back through the third.
 line('plain',1,[(.913,'A4',1.338,-.6),(2.387,'E5',.431,.61),(2.922,'D5',1.451,.326),(4.411,'B4',1.52,-.448),(6.2,'A4',1.243,-1.324)],-28.967,send=1.424)
 line('clar',2,[(2.482,'F#4',.942,.47),(3.607,'A4',1.842,.5),(5.565,'D5',1.334,-1.18),(7.069,'B4',.864,-2.6),(8.037,'A4',2.65,-1.195)],-30.044,swell=-1.39)
 line('flute',4,[(2.491,'E5',1.186,-.377),(3.653,'F#5',1.912,1.36),(5.719,'B4',1.118,-.2),(6.887,'D5',1.8,.38),(8.807,'E5',1.387,1.81)],-29.2,send=.713)
 # An answering low colour as the camera dips through the wake.
 line('bassoon',5,[(.46,'B3',1.412,.1),(2.17,'D4',1.021,-.6),(3.624,'E4',1.437,-1.72),(5.306,'C#4',1.974,-2.45)],-34.14)
 line('horn',6,[(1.3,'A3',2.317,-1.),(3.972,'F#3',3.387,-2.),(7.799,'E3',3.24,-3.1)],-31.6,tight=1.71,send=3.736)
 # Follow the rising light and the quick overarm in the foreground.
 line('clar',8,[(.952,'F#4',1.49,-2.6),(2.43,'A4',.625,-1.3),(3.047,'B4',.806,-.107),(3.947,'D5',2.8,.184),(6.883,'B4',.762,-1.5)],-30.13,send=1.34)
 line('oboe',9,[(2.529,'D5',.437,.05),(3.062,'E5',1.457,.221),(4.621,'C#5',.907,-.804),(5.561,'A4',1.623,-.45),(7.348,'F#4',.476,-2.78),(7.992,'G4',1.12,-1.11)],-31.12,tight=1.172)
 line('plain',10,[(2.806,'E5',.87,-2.66),(3.881,'D5',.978,-.05),(4.894,'B4',.966,.11),(5.928,'A4',1.824,-2.14),(7.825,'B4',1.145,-.25),(8.971,'D5',.426,-.93),(9.479,'E5',1.49,1.494),(11.094,'C#5',.507,-.22),(11.627,'D5',2.93,-.6)],-29.183)
 # A suspended brass phrase marks the high dive without an extra percussion hit.
 line('horn',10,[(3.56,'B3',1.092,-2.11),(4.72,'D4',2.089,-2.44),(7.261,'E4',1.187,-1.991),(8.433,'A3',1.278,-1.6),(9.863,'C#4',1.337,-.66),(11.543,'D4',3.43,.226)],-28.91,tight=1.036,v=2)
 line('horn',11,[(.68,'G3',2.41,-1.3),(3.834,'G3',2.176,-1.02),(6.286,'E3',1.491,-1.477),(7.992,'F#3',2.81,.642)],-34.017,tight=1.354,place=-.104,bend=-.018)
 # The clock and the balustrade. Let two small reed voices trade the opening interval.
 line('clar',13,[(2.98,'E4',1.034,-1.83),(4.268,'F#4',1.423,.12),(5.794,'C#5',.889,.56),(6.706,'B4',.579,-1.1),(7.25,'A4',.65,-.33),(7.968,'G4',2.731,-.42)],-30.64,send=-.717)
 line('oboe',14,[(3.442,'A4',.511,-2.1),(3.982,'B4',1.53,-.24),(5.53,'D5',.437,-.15),(6.081,'A4',1.916,-2.8),(8.124,'F#4',1.11,-1.066),(9.418,'A4',1.419,-1.613)],-31.246)
 line('flute',16,[(1.38,'D5',1.27,-.74),(2.888,'F#5',.9,.4),(3.978,'E5',2.348,-.29),(6.467,'B4',.766,-.978),(7.317,'D5',.418,-.7),(7.975,'E5',1.682,.11),(9.83,'A5',1.33,-.14)],-29.596,send=1.22)
 # Reprise in a wider register with the rising view. The bell and the water carry the release.
 line('horn',17,[(.377,'G3',1.379,-1.06),(1.877,'B3',.964,-1.1),(3.008,'D4',2.482,-.78),(5.75,'C#4',.846,.11),(6.812,'E4',.938,.289),(7.941,'A3',1.482,-.217),(9.609,'E4',.593,.334),(10.267,'D4',3.642,-.395)],-28.375,v=2)
 line('horn',18,[(.15,'E3',3.024,.16),(3.976,'F#3',2.161,.64),(6.59,'A3',3.049,.35)],-33.76,place=.176,swell=-1.181)
 line('plain',19,[(.037,'F#5',1.812,-.05),(2.1,'E5',1.465,-1.42),(3.88,'D5',2.457,-.81)],-29.238,send=2.211)
def air(a):
 for i,v in [(3,-37.),(6,-36.782),(9,-38.62),(11,-37.121),(12,-35.22),(13,-33.911),(16,-37.248),(18,-35.46),(19,-32.51)]:
  a.play('drum',hit(i,0),48,1.909,v,idx=6 if i in (3,12,13,19) else 7,send=1.157,bend=a.rng.uniform(-1.,2.))
 for i in [3,4,9,10,11,15,16,17,18]:
  for b,v,k in [(1.481,-43.64,1),(2.68,-41.745,3),(3.47,-45.511,4)]:
   a.play('hand',hit(i,b),60,.751,v,idx=k,bend=a.rng.uniform(-1.6,1.6),send=.8)
 for at0,dur,v,ii in [(4.277,1.912,-51.73,1),(13.935,3.74,-48.17,4),(20.263,2.313,-47.048,1),(31.767,2.671,-46.329,1),(51.776,2.263,-43.765,0)]:
  a.play('roll',at0,64,dur,v,idx=ii,atk=dur*.75,release=.813,swell=4.888,send=2.6)
def write_score():
 start=perf_counter()
 a=Orchestra()
 for part in [harmonies,plucked,voices,air]:
  part(a)
  print('Part',part.__name__,perf_counter()-start,'s',flush=True)
 a.dump()
if __name__=='__main__':
 write_score()
