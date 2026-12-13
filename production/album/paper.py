"""Produce the offline photograph album and align it with the film companion."""
from edition import *
from functools import lru_cache
from PIL import Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab import rl_config
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,Color
from reportlab.lib.utils import ImageReader
from collections import defaultdict
import textwrap,hashlib,json,math,sys
rl_config.useA85=0
A=root/'guide';imdir=root/'research'/'ref';proofs=A/'proofs'
W,H=960,720
L=42;R=W-L;cw=R-L
for n in ('bask400','bask525','osw400','osw525'):
 font=TTFont(n,str(A/'type'/(n+'.ttf')))
 font.face.name=(font.face.name.split(b'-')[0]+b'-'+n[-3:].encode())
 pdfmetrics.registerFont(font)
reg='bask400';head='bask525';small='osw400';cond='osw525'
ink='#0e272a';sea='#0a1c21';deep='#133437';warm='#efbd76';stone='#f5f1e7';sand='#fff8e8';light='#b5cdca';printblue='#3e5a59';bronze='#8a5119';rule='#b4c1ba';drule='#3e595a';accent='#176969'
out=here/'Sutro-Baths-photographs.pdf'
c=canvas.Canvas(str(out),pagesize=(W,H),pageCompression=1,initialFontName=reg,lang='en-US',invariant=1)
c.setTitle('Sutro Baths  /  The photographs behind the film')
c.setSubject('A San Francisco photograph album with 70 scans from the National Park Service and four Blender studies')
c.setAuthor('Sutro Baths film project')
c.setCreator('Sutro Baths film project')
c.setKeywords('San Francisco, Sutro Baths, Golden Gate National Recreation Area, Lands End, swimming, architecture, photography, Blender')
c.setViewerPreference('DisplayDocTitle','true')
c.setPageTransition(None)
@lru_cache(None)
def color(q):return HexColor(q)
def fill(q):c.setFillColor(color(q))
def rect(x,y,w,h,q):
 fill(q);c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def circle(x,y,r,q):
 fill(q);c.circle(x,H-y,r,stroke=0,fill=1)
def stroke(points,st,lw=1):
 c.setLineWidth(lw);c.setStrokeColor(color(st));c.setLineCap(1);c.setLineJoin(1)
 p=c.beginPath()
 for i,(x,y) in enumerate(points):(p.lineTo if i else p.moveTo)(x,H-y)
 c.drawPath(p,fill=0,stroke=1)
def poly(points,q,opacity=1):
 fill(q)
 if opacity<1:c.setFillAlpha(opacity)
 p=c.beginPath()
 for i,(x,y) in enumerate(points):(p.lineTo if i else p.moveTo)(x,H-y)
 p.close();c.drawPath(p,fill=1,stroke=0)
def hair(x,y,w,q,lw=.64):stroke([(x,y),(x+w,y)],q,lw)
def ruleline(y):hair(L,y,cw,drule if dark else rule)
def sigil(x0,y0,w,q):
 def line(pts,lw=.014):stroke([(x0+x*w,y0+y*w) for x,y in pts],q,lw*w)
 def a(r,t):return (r*.005*math.sin(t),.066-r*.00468*math.cos(t))
 for r in (100,88,32):line([a(r,i*math.pi/128.) for i in range(-64,65)])
 for i in range(-6,7):
  t=i*math.pi/12
  line((a(32,t),a(88,t)),.011)
  if i<6:line((a(88,t),a(65,t+math.pi/24),a(88,t+math.pi/12)),.011)
 line([(-.535,.068),(-.12,.068),(0,-.036),(.12,.068),(.535,.068)],.016)
 for j,r in enumerate([97,76,54]):
  line([(x*.005,.157+.08*j+.026*math.cos(math.pi*x/34.)) for x in range(-r,r+1,3)],.019)
def width(s,sz,face,ls=0.):return pdfmetrics.stringWidth(str(s),face,sz)+max(0,len(str(s))-1)*ls
metrics=[]
def label(x,y,s,sz,q,face=reg,ls=0.,align='left',maxw=0,minimum=None):
 s=str(s);w=width(s,sz,face,ls)
 if maxw and w>maxw:
  sz=sz*(maxw-(len(s)-1)*ls)/(w-(len(s)-1)*ls)
  if minimum:assert sz>=minimum,(page_n,sz,s)
  w=width(s,sz,face,ls)
 if align=='right':x-=w
 elif align=='center':x-=w*.5
 assert x>-.05 and x+w<W+.1 and 0<y<H,(page_n,x,w,y,s)
 assert all(ord(ch) in pdfmetrics.getFont(face).face.charToGlyph for ch in s),(page_n,s,[ch for ch in s if ord(ch) not in pdfmetrics.getFont(face).face.charToGlyph])
 fill(q)
 t=c.beginText(x,H-y);t.setFont(face,sz);t.setCharSpace(ls);t.textOut(s);t.setCharSpace(0);c.drawText(t)
 metrics.append((page_n,round(x,2),round(y,2),round(w,2),round(sz,2),s))
 return w
def wrap(s,w,sz,face):
 # Dynamic programming prevents conspicuous short rows in the short captions.
 words=s.split();n=len(words);pen=[0.]*(n+1);br=[0]*(n+1);sp=width(' ',sz,face)
 wid=[width(s,sz,face) for s in words]
 for first in reversed(range(n)):
  line=-sp;pen[first]=1e12
  for end in range(first+1,n+1):
   line+=wid[end-1]+sp
   if line>w+.001:break
   u=(w-line)/w
   cost=(u*u if end<n else u*u*.28+.38*(u>.79))
   if words[end-1] in ['a','A','an','the','The','in','at','of','or','with','to','on','and']:cost+=.012
   if end<n and words[end-1].endswith('.'):cost-=.01
   if cost+pen[end]<pen[first]:pen[first]=cost+pen[end];br[first]=end
   if end==n:break
 assert not n or pen[0]<1.e10,(s,w,sz)
 i=0;out=[]
 while i<n:
  j=br[i];out.append(' '.join(words[i:j]));i=j
 return out
def para(x,y,s,w,sz,q,leading=None,face=reg,rows=20):
 z=sz
 while z>sz*.79:
  lines=wrap(s,w,z,face)
  if len(lines)<=rows:break
  z-=.25
 assert len(lines)<=rows,(page_n,s,len(lines))
 gap=(leading or sz*1.47)*z/sz
 for i,line in enumerate(lines):label(x,y+gap*i,line,z,q,face)
 return y+gap*(len(lines)-1)
def norm(k):return 'N%02d'%k if isinstance(k,int) else k
def entry(k):return catalog[norm(k)]
def refimg(k):return imdir/(norm(k)+'.jpg')
def hit(x,y,w,h,dst):
 box=(x,H-y-h,x+w,H-y)
 if dst.startswith('http'):c.linkURL(dst,box,relative=0,thickness=0)
 else:c.linkRect('',dst,box,relative=0,thickness=0)
def pointer(x,y,s,dst,q=None,sz=11.8):
 q=q or (warm if dark else accent)
 if dst in urls:dst=urls[dst]
 drawn=label(x,y,s,sz,q,cond,.23)
 r=x+drawn+10
 points=[(r,y-1),(r+6,y-7),(r+6,y-2)] if dst.startswith('http') else [(r,y-4),(r+7,y-4),(r+3.5,y-.5)]
 end=[(r+1,y-7),(r+6,y-7)] if dst.startswith('http') else [(r+3.5,y-7.5),(r+7,y-4)]
 stroke(points,q,1.1);stroke(end,q,1.1);hit(x-4,y-sz-3,drawn+28,sz+10,dst)
 return drawn+25
@lru_cache(None)
def dims(path):
 with Image.open(path) as im:return im.size
def photograph(src,x,y,w,h,fillbox=False,adjust=.5,ay=.5,link=None):
 iw,ih=dims(str(src))
 k=(max if fillbox else min)(w/iw,h/ih);pw,ph=iw*k,ih*k
 dx,dy=x+adjust*(w-pw),y+ay*(h-ph)
 c.saveState()
 if fillbox:
  p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=0,fill=0)
 c.drawImage(str(src),dx,H-dy-ph,pw,ph,mask=None)
 c.restoreState()
 if link:hit(x,y,w,h,link)
 return (dx,dy,pw,ph)
def img(k,x,y,w,h,**kw):
 return photograph(refimg(k),x,y,w,h,link=entry(k)['href'],**kw)
def folio(k):return str(k).zfill(2)
def tag(k):return 'chapter%02d'%k
def entrytag(p):
 if p['kind']=='chapter':return tag(p['section'])
 if p['num']:return norm(p['num'][0])
 return 'plan' if p['kind']=='plan' else 'still'+str(p['ix'])
def populate():
 data=[];mapref={};sections=[]
 for i,(name,pages) in enumerate(chapters,1):
  sections.append((i,name,len(data)+3,pages[0]['num'][0]))
  for p in pages:
   p.update(section=i,section_title=name,folio=len(data)+3)
   for n in p['num']:mapref[n]=len(data)+3
   data.append(p)
 return data,mapref,sections
pages,index,sections=populate()
tot=len(pages)+3
page_n=1;dark=False
def begin(key,name,shade=False,lev=0,extra=()):
 global page_n,dark
 page_n=c.getPageNumber();dark=shade
 c.bookmarkPage(key,fit='Fit')
 for e in extra:
  if e!=key:c.bookmarkPage(e,fit='Fit')
 c.addOutlineEntry(name,key,level=lev,closed=lev==0)
 rect(0,0,W,H,sea if shade else stone)
def end():c.showPage()
def foot(p,refs=True):
 q=light if dark else printblue;v=warm if dark else bronze
 if refs and p.get('ref'):
  dst,txt=p['ref']
  if dst in [norm(n) for n in p['num']]:dst=entry(dst)['href']
  pointer(L,645,txt,dst)
 ruleline(666)
 label(L,692,'SUTRO BATHS',11.6,v,cond,1.67);hit(L,674,99,25,'cover')
 label(W/2,692,'CONTENTS',10.9,q,cond,1.54,'center');hit(W/2-47,674,94,25,'contents')
 label(R-48,692,'PLATE INDEX',10.9,q,cond,1.5,'right');hit(R-153,674,110,25,'index')
 label(R,693,folio(page_n),15,v,cond,1.05,'right')
def header(p,memo='PHOTOGRAPHIC RECORD'):
 q=light if dark else printblue;v=warm if dark else bronze
 s=p['section']
 label(L,40,folio(s),15,v,cond,.8);stroke([(L+32,26),(L+32,42)],drule if dark else rule,.94)
 l=label(L+48,40,p['section_title'].upper(),11.8,q,cond,1.71)
 hit(L,20,55+l,30,tag(s))
 label(R,40,memo,11.5,q,cond,1.5,'right')
 ruleline(59)
def source(k,x,y,w,nosep=False):
 v=entry(k);q=light if dark else printblue;title=sand if dark else ink;code=warm if dark else bronze
 desc=v['label'];date=v['date'];credit=v['holder'];rec=v['code']
 if not nosep:hair(x,y-19,w,drule if dark else rule)
 label(x,y,norm(k),13.2,code,cond,.48)
 label(x+40,y,desc,12.35,title,head,0,'left',w-40,9.15)
 label(x,y+22,date,11.5,q,cond,.12,maxw=w*.5)
 if rec:label(x+w,y+22,rec,11.52,q,small,.14,'right',w*.49)
 label(x,y+40,credit,11.3,q,small,.12,'left',w)
 hit(x,y-13,w,58,v['href'])
def initial(s,x,y,b,ln):
 # A small ordinal on the chapter openers.
 label(x,y,s,ln,b,small,1.)
from content import people,tc
cams=json.loads((A/'presscam.json').read_text())
def titlepage():
 begin('cover','Sutro Baths',True)
 sigil(L+40,80,74,warm)
 label(L+109,105,'Sutro Baths',68,sand,head,-1.5)
 label(R,67,'SAN FRANCISCO',14.5,warm,cond,3.85,'right')
 label(R,97,'1890 – 1966',18,light,small,2.4,'right')
 # A single wipe between the April view and our fixed camera, like the HTML guide.
 top=146;span=403
 for side,suffix in enumerate(['old','new']):
  c.saveState()
  p=c.beginPath();p.rect(L+side*cw*.5,H-top-span,cw*.5,span);c.clipPath(p,stroke=0,fill=0)
  photograph(proofs/('N42-'+suffix+'.jpg'),L,top,cw,span,True,ay=.51)
  c.restoreState()
 hit(L,top,cw,span,'N42')
 stroke([(W/2,top),(W/2,top+span)],warm,2.1)
 poly([(W/2-7,top),(W/2+7,top),(W/2,top+7)],warm)
 poly([(W/2-7,top+span),(W/2+7,top+span),(W/2,top+span-7)],warm)
 label(L,572,'N42   /   D. H. WULZEN   ·   APRIL 8, 1900',11.3,light,cond,1.4)
 label(R,572,'THE MAIN DECK   /   BLENDER STUDY  01',11.3,light,cond,1.4,'right')
 label(L,659,'The photographs behind the film',33.7,sand,reg,-.65)
 pointer(R-144,657,'Explore the album','contents',warm,16)
 end()
def listing():
 begin('contents','Contents')
 label(L,54,'SUTRO BATHS   /   PHOTOGRAPH ALBUM',12,bronze,cond,1.7)
 label(R,55,'GOLDEN GATE NATIONAL RECREATION AREA',11.5,printblue,cond,1.3,'right')
 ruleline(72)
 label(L,129,'Contents',41,ink,head,-.5)
 pointer(417,124,'Camera plan','plan',accent,13.4)
 pointer(563,124,'Hall still','still12',accent,13.4)
 pointer(672,124,'Slide still','still8',accent,13.4)
 pointer(801,124,'Plate index','index',accent,13.4)
 t='Select a chapter to begin. Each full scan opens its National Park Service record online. The N numbers match the film companion. Use the links below each page to move around the album.'
 para(L,166,t,cw-16,14.5,printblue,22.5,rows=2)
 captions=['The shore, construction and the sweep of the roof','A visit from the street to the promenade','The pools and four reconstructed views','Admission, swimming races and the slides','The rink, the Sky Tram and a new entrance','The fire of 1966 and the remains of the hall']
 for i,name,f,n in sections:
  y=213+73.1*(i-1)
  hair(L,y,cw,rule)
  photograph(refimg(n),L,y+8.55,110,56,True)
  label(L+137,y+45,folio(i),23,bronze,small,.55)
  label(L+193,y+43,name,19.4,ink,reg,-.25)
  label(515,y+40,captions[i-1],14.5,printblue,small,.01,maxw=345)
  label(R,y+43,folio(f),19,accent,cond,.8,'right')
  hit(L,y+1,cw,71,tag(i))
 foot({})
 end()
def opener(p):
 n=p['num'][0];i=p['section']
 label(L,53,'SUTRO BATHS',12.3,warm,cond,1.75)
 label(R,53,'SAN FRANCISCO   /   PHOTOGRAPHIC RECORD',11.6,light,small,1.75,'right')
 ruleline(72)
 left=293;x=L+left+24;w=R-x
 initial(folio(i),L,169,warm,62)
 hair(L,199,54,warm,1.3)
 last=para(L,260,p['title'],left-6,37.4,sand,46.4,head,3)
 pos=para(L,last+57,p['text'],left-12,15.8,light,24.5,rows=9)
 assert pos<607,(pos,p)
 img(n,x,101,w,425)
 source(n,x,576,w)
 follow=pages[p['folio']-2]
 pointer(L,611,'Next plate',entrytag(follow),warm,13)
 foot(p)
 end()
def plate(p):
 n=p['num'][0];i=p['section']
 header(p)
 widthpic=551;xx=642;ww=R-xx
 pos=para(xx,174,p['title'],ww,34.1,ink,43.5,head,3)
 hair(xx,pos+32,46,bronze,1.45)
 pos=para(xx,pos+79,p['text'],ww,16.1,printblue,24.7,rows=11)
 assert pos<599,(pos,p)
 img(n,L,82,widthpic,443)
 source(n,L,573,widthpic)
 pointer(xx,612,'View the source record',entry(n)['href'],accent,12.8)
 foot(p)
 end()
def duo(p,study=False):
 n=p['num'][0]
 header(p,'BLENDER STUDY    /    '+folio(p['ix']) if study else 'PHOTOGRAPHIC RECORD')
 label(L,116,p['title'],35.1,sand if study else ink,head,-.58,maxw=cw)
 x2=494
 w=R-x2
 img(n,L,139,w,329)
 y=499
 source(n,L,y,w)
 if study:
  k=norm(n);m=p['ix']
  pair=p['pair'];cam=cams[m-1]
  assert cam['key']==k
  photograph(proofs/(k+'-new.jpg'),x2,139,w,329)
  hair(x2,y-19,w,drule)
  label(x2,y,folio(m),13.2,warm,cond,.48)
  label(x2+39,y,pair['name'],12.35,sand,head)
  label(x2,y+22,'Blender study   /   fixed camera',11.5,light,cond,.12)
  label(x2,y+40,'Camera height above water   %.1f m'%cam['x'][2],11.3,light,small,.12)
  pointer(R-108,y+40,'Camera plan','plan',warm,12.1)
 else:
  j=p['num'][1];img(j,x2,139,w,329)
  source(j,x2,y,w)
 t=para(L,574,p['text'],cw-9,15.6,sand if study else ink,23,rows=3)
 assert t<624,(t,p)
 foot(p)
 end()
def cinema(p):
 k=p['ix'];n,alt,f=people[k-1]
 photograph(proofs/(folio(k)+'.jpg'),0,0,W,540)
 label(L,576,'FILM STILL   /   '+folio(k),11.7,warm,cond,1.5)
 label(L,618,p['title'],26,sand,head,-.34,maxw=323)
 label(L,643,'FRAME '+str(f)+'     ·     '+tc(f)+'     /     24 FPS',11,light,cond,1.1)
 last=para(396,574,p['text'],R-396,13.8,sand,20.,rows=4)
 if p.get('ref'):
  assert last<631,(last,p)
  pointer(396,646,p['ref'][1],p['ref'][0])
 foot(p,False);end()
def drawmap():
 sys.path.insert(0,str(root))
 from spec import SLIDES,BOARDS,local2world
 shaft='#aab8b1';darker='#283f3f';moss='#415957';st='#abb7a7';m=4.30
 x0=104.;y0=490.35
 X=lambda x:x0+x*m
 Y=lambda y:y0-y*m
 def tr(points):return [(X(i),Y(j)) for i,j in points]
 def line(a,b,q=st,w=.75):stroke(tr([a,b]),q,w)
 def box(x0,y0,x1,y1,t):rect(X(x0),Y(y1),(x1-x0)*m,(y1-y0)*m,t)
 def dot(x,y,r,clr):circle(X(x),Y(y),r,clr)
 box(0,-8.4,46.8,84,darker)
 box(46.8,3.22,58.5,84,darker)
 box(0,3.22,46.8,81.7,'#205c63')
 box(22,22.1,46.8,81.3,moss)
 box(0,-.5,46.8,3.22,moss)
 box(46.8,3.22,50.53,81.3,moss)
 for i in range(15):
  yy=i*.705+.166+(1.08 if i>=6 else 0)
  line((0,3.22-yy),(46.8,3.22-yy),'#81938a',.35)
  line((46.8+yy,3.22),(46.8+yy,81.3),'#81938a',.35)
 for i in range(6):
  box(50.53,5.45+i*13,58.5,6.55+i*13,darker)
 for i in range(4):
  box(3.2+13*i,-8.4,4.2+13*i,-.5,darker)
 for j in range(5):
  y=31.3+j*9.34;box(24.6,y+.49,46.8,y+8.86,['#266d74','#266770','#20616b','#1d5763','#155260'][j])
 box(24.6,78.46,46.8,79.58,'#41827f')
 for a in [(0,3.22,46.8,3.22),(46.8,3.22,46.8,81.3),(0,81.3,22,81.3),(22,22.1,22,81.3),(22,22.1,46.8,22.1),(24.6,31.3,24.6,81.3)]+[(24.6,31.3+j*9.34,46.8,31.3+j*9.34) for j in range(6)]:
  line(a[:2],a[2:])
 stroke(tr([(0,-8.4),(0,84),(58.5,84),(58.5,3.22),(46.8,3.22),(46.8,-8.4),(0,-8.4)]),st,.95)
 box(32.42,81.6,38.6,84.05,'#74785f')
 dot(35.54,82.35,4.8,warm)
 dot(35.54,82.35,3.88,sea)
 stroke(tr([(34.88,82.6),(35.54,82.35),(35.84,81.94)]),warm,.9)
 line((35.54,84),(35.54,86.16),warm,.75)
 for x in (0,23.4,46.8):
  for i in range(1,12):
   dot(x,7*i,2.1,st)
   dot(x,7*i,1.4,sea)
 for a in SLIDES+BOARDS:
  P=(a[0],a[1]);b=local2world(a,a[4],0)
  slide=a in SLIDES
  line(P,b,sea,6.2 if slide else 4.3)
  line(P,b,warm if slide else sand,4.7 if slide else 2.85)
  if slide:line(P,b,bronze,1.55)
 label(X(35.54),Y(87.35),'CLOCK GALLERY',10.16,light,cond,1.4,'center')
 label(X(34.4),Y(25.49),'DECK',10.35,light,cond,1.55,'center')
 label(X(-5.8),Y(84.2),'N',11.7,warm,cond,1.2,'center')
 poly(tr([(-5.8,82.4),(-7.08,76.5),(-5.8,77.7)]),warm)
 stroke(tr([(-5.8,82.4),(-4.52,76.5),(-5.8,77.7),(-5.8,82.4)]),warm,.8)
 for tx,ty,txt,dir in [(-4.4,41,'WEST WINDOWS',90),(62.9,41,'SPECTATOR GALLERY',-90),(7.3,43,'SALTWATER PLUNGE',90)]:
  c.saveState();c.translate(X(tx),H-Y(ty));c.rotate(dir)
  c.translate(-150,-H+50)
  label(150,50,txt,10.53,light if tx!=7.3 else '#c5ece8',cond,1.49,'center');c.restoreState()
 line((48.5,-1),(58.5,-1),light,.95)
 for yy in [48.5,53.5,58.5]:line((yy,-1.6),(yy,-.4),light,.84)
 label(X(53.5),Y(-5.05),'10 m',10.5,light,small,.16,'center')
 # The four study cameras face along the central axis of each lens.
 for i,cam in enumerate(cams,1):
  x,y,_=cam['x'];d=math.radians(cam['angles'][0]);sx,sy=X(x),Y(y)
  pt=lambda a,r:(sx+math.sin(a)*r,sy-math.cos(a)*r)
  c.saveState()
  poly([(sx,sy),pt(d-.385,57),pt(d+.385,57)],warm,.26)
  c.restoreState()
  stroke([pt(d-.385,57),(sx,sy),pt(d+.385,57)],warm,.74)
  poly([pt(d-.22,17),pt(d,27),pt(d+.22,17)],warm)
  circle(sx,sy,12.51,warm);circle(sx,sy,11.05,sea)
  label(sx,sy+4.5,folio(i),11.9,sand,cond,.35,'center')
  hit(sx-14,sy-14,28,28,cam['key'])
def mapleaf(p):
 header(p,'CAMERA PLAN')
 rect(L,84,371,555,sea)
 drawmap()
 x=453;w=R-x
 label(x,132,p['title'],30,ink,head,-.6,maxw=w)
 last=para(x,166,p['text'],w-3,14.5,printblue,21.9,rows=5)
 assert last<285,last
 for j,pair in enumerate(pairs,1):
  t=306+52.4*(j-1)
  hair(x,t-29,w,rule)
  label(x,t+3,folio(j),17.6,bronze,cond,.71)
  label(x+48,t+3,pair['name'],17.2,ink,reg,-.15)
  label(R-29,t+2,pair['id']+'     /     p. '+str(index[int(pair['id'][1:])]),12.5,accent,cond,.5,'right')
  stroke([(R-12,t-2),(R-4,t-2),(R-8,t-6)],accent,1.2)
  stroke([(R-8,t+2),(R-4,t-2)],accent,1.2)
  hit(x,t-28,w,51,pair['id'])
 hair(x,487,w,rule)
 label(x,519,'READING THE PLAN',11.6,bronze,cond,1.55)
 para(x,548,'The plan shows the model at pool level. Select a number to open a study. Camera positions are estimates. Three views look north from within or beyond the south gallery. Their cameras omit the nearest structure.',w-4,13.6,printblue,20.3,rows=4)
 pointer(x,641,p['ref'][1],p['ref'][0])
 foot(p,False);end()
def grid():
 begin('index','Plate index',True)
 label(L,55,'SUTRO BATHS   /   PARK ARCHIVES',12,warm,cond,1.5)
 label(R,55,'GOLDEN GATE NATIONAL RECREATION AREA',11.6,light,cond,1.7,'right')
 ruleline(72)
 label(L,127,'Plate index',38,sand,head,-.41)
 label(R,120,'SELECT A PLATE   /   PAGE NUMBERS IN GOLD',12,light,small,1.08,'right')
 cols=7;rows=10;cw0=(cw+18)/cols;rh=32.95
 for n in range(1,71):
  col=(n-1)//rows;row=(n-1)%rows;x=L+col*cw0;t=151+row*rh
  if n%10==1:hair(x,t,cw0-18,drule,.95)
  hair(x,t+rh,cw0-18,drule,.66)
  label(x+5,t+22,norm(n),14.1,sand,cond,.76)
  label(x+cw0-23,t+22,folio(index[n]),14.2,warm,small,.63,'right')
  hit(x,t+.66,cw0-18,rh-1.28,norm(n))
 label(L,518,'THE PHOTOGRAPHS',11.4,warm,cond,1.45)
 label(500,518,'THE RECONSTRUCTION',11.4,warm,cond,1.45)
 para(L,545,'The National Park Service identifies all 70 items in its Sutro Baths gallery as public domain. The plates keep the original margins and credits. Some records are variant prints or printed notices. Captions flag conflicting dates.',411,13.5,sand,19.6,rows=5)
 para(500,545,'The film imagines the hall around 1900. Details such as the slides and clock come from different years. The cover pairs a crop of N42 with a Blender study. The two film stills use a shorter shutter to show fine detail.',R-500,13.5,sand,19.6,rows=5)
 pointer(L,647,'National Park Service gallery','PHOTOS')
 pointer(500,647,'Four camera studies','plan')
 foot({});end()
def book():
 titlepage();listing()
 kinds=dict(chapter=opener,single=plate,double=duo,study=lambda p:duo(p,True),plan=mapleaf,film=cinema)
 for p in pages:
  k=p['kind'];num=[norm(n) for n in p['num']]
  if k=='chapter':heading=folio(p['section'])+'    '+p['title']
  else:heading=('  '.join(num)+'    ' if num else '')+p['title']
  begin(entrytag(p),heading,k in ('chapter','film','study'),int(k!='chapter'),num)
  assert page_n==p['folio']
  kinds[k](p)
 grid()
 assert page_n==tot==50
 c.save()
 (here/'metrics.json').write_text(json.dumps(metrics,indent=None,ensure_ascii=False))
 print(tot,'pages',len(index),'plates,',len(metrics),'lines',out.name,out.stat().st_size)
 print('Smallest type',sorted(metrics,key=lambda m:m[4])[:3])
if __name__=='__main__':book()
