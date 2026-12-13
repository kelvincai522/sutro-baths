"""The camera plan in the native coordinates of the 3D scene.
One metre in the model occupies ten design units. North is at the top."""
from pathlib import Path
import math,sys,html,json
from math import degrees,sin,cos,pi
import numpy as np
G=Path(__file__).resolve().parent
ROOT=G.parent
sys.path[:0]=[str(G),str(ROOT),str(ROOT/'post')]
from spec import SLIDES,BOARDS,local2world
from cues import marks
import boweye
trace=boweye.path()
assert trace.shape==(1441,8)
x0=80;y0=915
s=10
def X(x):return int(round(x0+s*x,0)) if x==int(x) else round(x0+s*x,2)
def Y(y):return int(round(y0-s*y,0)) if y==int(y) else round(y0-s*y,2)
def pt(x,y):return ('%g'%X(x))+','+('%g'%Y(y))
def state():
 mm=np.cumsum([0]+[float(x) for x in np.linalg.norm(np.diff(trace[:,:3],axis=0),axis=1)])
 return [[round(float(X(x)),2),round(float(Y(y)),2),round(float(z),3),round(float(a),2),round(float(lens),2),round(float(m),2),round(float(pitch),2),round(float(focus),2)] for m,(x,y,z,a,pitch,roll,lens,focus) in zip(mm,trace)]
def media_plan(active=True,with_labels=True):
 out=[]
 emit=out.append
 emit('<svg class="plan" viewBox="0 0 730 1056" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="Plan of the model. The camera travels north along the main pool, dips underwater, circles the north end, then crosses the smaller baths.">')
 emit('''<defs>
 <pattern id="planks" width="7" height="8" patternUnits="userSpaceOnUse"><rect width="7" height="8" fill="#425954"/><path d="M0 .6 H7" stroke-width="1.05" stroke="#516760"/></pattern>
 <pattern id="fins" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M0 3 V22 M6 3 V22" stroke-width="1.1" stroke="#566762"/></pattern>
 <pattern id="ripples" width="25" height="22" patternUnits="userSpaceOnUse"><path d="M0 5 Q6 .7 12.5 5 T25 5 M4 16 Q9 12.5 14 16 T24 16" fill="none" stroke="#77c9c2" stroke-opacity=".16" stroke-width="1.6"/></pattern>
 <linearGradient id="salt" x1="0" x2="0" y1="1" y2="0"><stop stop-color="#1e696c"/><stop offset=".82" stop-color="#12515b"/><stop offset="1" stop-color="#10454f"/></linearGradient>
 <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#fff8da" stop-opacity=".61"/><stop offset=".98" stop-color="#fff0bc" stop-opacity=".18"/></linearGradient>
 <clipPath id="shell"><path d="M80 75 H665 V999 H80z"/></clipPath>
 </defs>''')
 def path(a,color='#96b7ae',w=1.42,fill='none',other=''):
  emit(f'<path d="{a}" fill="{fill}" stroke="{color}" stroke-width="{w}" {other}/>')
 def line(b,color='#96b7ae',w=1.42,other=''):
  path('M'+' '.join(pt(u,v) for u,v in b),color,w,other=other)
 def rect(u,v,x,y,c='#344943',edge='none',w=1.36,**kw):
  emit(f'<rect x="{X(u)}" y="{Y(y)}" width="{round((x-u)*s,2)}" height="{round((y-v)*s,2)}" fill="{c}" stroke="{edge}" stroke-width="{w}"/>')
 def circ(x,y,r,c,edge='none',w=1.5):
  emit(f'<circle cx="{X(x)}" cy="{Y(y)}" r="{r}" fill="{c}" stroke="{edge}" stroke-width="{w}"/>')
 def word(x,y,t,size=23,spacing=2,c='#aec6bd',turn=0,anchor='middle'):
  emit(f'<text x="{X(x)}" y="{Y(y)}" transform="rotate({turn} {X(x)} {Y(y)})" text-anchor="{anchor}" dominant-baseline="central" fill="{c}" letter-spacing="{spacing}" font-family="Oswald, sans-serif" font-weight="420" font-size="{size}">{t}</text>')
 ink='#091b1f';hot='#ffd58d';ivory='#fff8df';gilt='#c7884c'
 emit('<g clip-path="url(#shell)">')
 # Lower rooms, aisles, perimeter and seating.
 rect(0,-8.4,58.5,84,'#263a39')
 rect(0,0,46.8,84,'url(#salt)')
 rect(0,0,46.8,84,'url(#ripples)')
 rect(0,-.5,46.8,3.22,'url(#planks)','#839789')
 rect(46.8,3.22,50.532,81.51,'url(#planks)','#839789')
 rect(50.53,3.22,58.5,81.5,'#263935')
 for k in range(15):
  yy=.166+k*.705+(1.08 if k>=6 else 0)
  a=3.221-yy;b=46.8+yy
  line([(0,a),(46.8,a)],'#566860',1.35)
  line([(b,3.22),(b,81.51)],'#566860',1.35)
 for i in range(6):
  y=6+13*i
  rect(48,y-.566,58.5,y+.566,'#2a403c')
 for i in range(4):
  x=3.7+13*i
  rect(x-.44,-8.4,x+.44,1,'#2a403c')
 for i in range(3):
  y=[9.83,28.64,65.795][i]
  for lo,hi in [(y,y+5.88),(y+7.668,y+12.331)]:
   rect(47.68,lo,49.57,hi,'#324a45','#82958a',1.34)
   for yy in np.linspace(lo,hi,12):line([(47.68,yy),(49.57,yy)],'#98ac9a',.95)
 # Salt and fresh water, galleries and deck.
 rect(22.11,22.116,46.813,81.07,'#286665')
 for i,y in enumerate([31.3+9.34*i for i in range(5)]):
  rect(24.6,y+.46,46.79,y+8.89,['#236970','#22616a','#1c5d67','#1b5861','#16575f'][i])
  rect(24.6,y+.46,46.79,y+8.89,'url(#ripples)')
 rect(22,22.1,24.69,81.075,'url(#planks)','#a0ae98')
 rect(24.4,22.1,46.815,31.29,'url(#planks)')
 line([(22,31.29),(46.815,31.29)],'#a0ae98')
 line([(22,22.1),(46.815,22.1)],'#a0ae98',1.7)
 for i in range(6):
  y=31.3+9.34*i;rect(24.65,y-.47,46.83,y+.47,'#526964','#a0ae98')
 rect(.04,81.3,23.54,83.981,'url(#planks)','#8da69b')
 rect(23.54,79.58,46.81,83.981,'url(#planks)','#8da69b')
 rect(46.85,81.11,58.51,83.981,'#3b554d')
 # Tabernacle with clock and the paired stairs.
 rect(32.42,81.6,38.6,84.09,'#626f57','#d3b87b',1.5)
 circ(35.54,82.4,10,ink,hot,2.5)
 line([(35,82.59),(35.54,82.4),(35.97,81.91)],hot,2.3)
 for (x,y,a,w) in [(29.39,21.16,0,1.4),(21.04,37.745,-90,1.4)]:
  emit(f'<g transform="rotate({a} {X(x)} {Y(y)})">')
  rect(x-w,y-.86,x+w,y+.87,'url(#planks)','#b0b59c')
  for dx in [1,-1]:
   for xx in np.linspace(1.5,3.36,8):line([(x+dx*xx,y-.83),(x+dx*xx,y+.83)],'#adb59d',1.3)
  line([(x-3.36,y-.82),(x+3.36,y-.82)],'#adb59d')
  emit('</g>')
 # Rail heads and columns.
 for x in (0,23.4,46.8):
  for j in range(1,12):
   y=j*7
   rect(x-.47,y-.47,x+.47,y+.47,'#182b2b','#aeb6a2',1.4)
 for k in range(1,120):
  y=k*.7
  line([(.05,y),(.38,y)],'#b0c2b6',1.18)
 for base in BOARDS:
  x,y,h,a,L=base
  p=local2world(base,L,0)
  line([(x,y),p],'#122929',10)
  line([(x,y),p],'#e7e2ba',6)
 for base in SLIDES:
  x,y,h,a,L=base
  p=local2world(base,L,0)
  line([(x,y),p],'#182c2c',14)
  line([(x,y),p],'#d29359',10)
  line([(x,y),p],'#8d582f',4)
  for d in (.19,L-.3):
   line([local2world(base,d,-.616),local2world(base,d,.616)],'#ffc582',2)
 line([(20.95,30.06),(20.95,74.57)],'#91b0a7',1.65)
 for y in [33.22,49.69,62.43,65.54,71.94]:
  for l in [-1,1]:circ(20.948,y+l*.391,2.52,'#a3c2b7')
 emit('</g>')
 path('M80 75 H665 V883 H548 V999 H80 Z','#a5b6a2',2.3)
 path('M665 883 V1001 H548 V883 Z','none',0,'#0d2428')
 path('M80 75 V881 H548 V119 M80 102 H316 V118 H548','#afc5b1',1.41)
 # Outside labels and frame.
 if with_labels:
  word(35.54,87.65,'CLOCK GALLERY',24,3.25)
  line([(35.54,84.22),(35.54,85.92)],'#7e9989',1.9)
  word(-4.18,43,'WEST WINDOWS',23,4,turn=-90)
  word(62,43,'SPECTATOR GALLERY',23,4,turn=90)
  word(22.42,-11.21,'SOUTH PROMENADE',23,3.4)
  word(3.39,26.7,'SALTWATER  PLUNGE',22,2.8,'#bfddd1',turn=-90)
  word(43.05,52.91,'SMALLER BATHS',21,2.9,'#bfddd1',turn=-90)
  word(35.49,26.55,'DECK',23,3.7,'#d2cfad')
  word(-4.66,84.31,'N',24,1.2,'#ecc48c')
  path('M33.4 98 L22 145 L33.4 134 L44.8 145 Z','#ecc48c',1.6)
  path('M33.4 98 L22 145 L33.4 134 Z','none',0,'#ecc48c')
  word(53.75,-5.34,'10 m',24,1.55,'#cbdbcd')
  for i in range(2):
   rect(48.75+i*5,-2.8,53.75+i*5,-2.22,'#9bb1a4' if not i else 'none','#9bb1a4',1.38)
  for x in (48.75,53.75,58.75):line([(x,-2.82),(x,-1.67)],'#9bb1a4',1.35)
 # True path, every third frame at this map scale. Breaks show only the time submerged.
 def d(a,b):
  return 'M'+' '.join(pt(*trace[i,:2]) for i in [*range(a,b,3),b])
 path(d(0,1440),'#0c312f',9.8)
 for a,b,c,w,attr in [(0,447,'#f5c580',4.8,''),(447,525,'#9aeae1',5.53,'stroke-dasharray="6 6"'),(525,1440,'#f5c580',4.8,'')]:
  path(d(a,b),c,w,other=attr)
 end=trace[-1]
 circ(*end[:2],10,ink,hot,3.1)
 circ(*end[:2],4.5,hot)
 if active:
  emit('<g id="plan-cone" aria-hidden="true" transform="translate(511.6 869.37) rotate(-32.5)"><path id="fan" d="M0 0 L-83 -97 L83 -97 Z" fill="url(#beam)" stroke="#ffecb4" stroke-width="1.7" stroke-opacity=".74" /></g>')
 for i,(f,n) in enumerate(marks,1):
  x,y=trace[f,:2]
  keys=(f' data-goto="{f+1}" role="button" tabindex="0" aria-label="Go to {n}, {math.floor(f/24)} seconds"' if active else '')
  emit(f'<g class="map-mark" {keys} transform="translate({X(x)} {Y(y)})"><title>{n}</title>')
  if active:emit('<circle r="26.6" fill="transparent"/>')
  emit('<circle class="marker" r="18.65" fill="#0c2527" stroke="#ffd38b" stroke-width="2.8"/>')
  emit('<text text-anchor="middle" y="8" font-size="23" font-family="Oswald, sans-serif" font-weight="460" fill="#fff1cf">'+str(i).zfill(2)+'</text>')
  emit('</g>')
 if active:emit('<g id="camera" transform="translate(511.6 869.37)" pointer-events="none" aria-hidden="true"><circle class="halo" r="25.15" stroke="#ffefb4" stroke-width="3.8" fill="none"/><circle id="beacon" r="9" fill="#fff6df" stroke="#162f2d" stroke-width="3.4"/></g>')
 emit('</svg>')
 return ''.join(out)
if __name__=='__main__':
 (G/'route.json').write_text(json.dumps(state(),separators=(',',':')))
 (G/'plan.svg').write_text(media_plan())
 (G/'plate.svg').write_text(media_plan(False))
