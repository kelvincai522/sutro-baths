from paper import *
import pymupdf as fitz
from itertools import combinations
pdf=fitz.open(out)
proof=here/'proof'
proof.mkdir(exist_ok=True)
assert len(pdf)==tot and [q[-1] for q in pdf.get_toc()]==list(range(1,tot+1))
all_links=Counter()
fonts=set()
files={}
wrong=[]
visited=Counter()
sheets=[]
checkids=set()
bounds=fitz.Rect(0,0,960,720);expected={entry(n)['href'] for n in range(1,71)}
for i,pg in enumerate(pdf,1):
 assert pg.rect==bounds and len(pg.get_text())>50
 for f in pg.get_fonts():
  if f[0] not in fonts:assert len(pdf.extract_font(f[0])[-1])>=896
  fonts.add(f[0])
 for b in pg.get_text('dict',flags=0)['blocks']:
  if b['type']:continue
  for ln in b['lines']:
   assert fitz.Rect(ln['bbox']) in bounds,(i,ln['bbox'])
   for span in ln['spans']:
    assert span['size']>9.9 and '\ufffd' not in span['text']
 got=[]
 for rec in pg.get_images():
  x=rec[0]
  if x not in files: files[x]=hashlib.sha256(pdf.extract_image(x)['image']).hexdigest()
  got.append(files[x])
 ann=pg.get_links()
 for a in ann:
  assert a['kind'] in [1,2] and a['from'] in bounds
  if a['kind']==1:
   assert 0<=a['page']<len(pdf)
   visited[a['page']+1]+=1
  else:
   all_links[a['uri']]+=1
   assert a['uri'] in set(urls.values())|expected,a['uri']
 for a,b in combinations(ann,2):
  overlap=(a['from']&b['from']).get_area()
  assert overlap<24,(i,overlap,a,b)
 if i in range(3,tot):
  p=pages[i-3]
  for n in p['num']:
   assert hashlib.sha256(refimg(n).read_bytes()).hexdigest() in got,(i,n)
   dest=entry(n)['href']
   assert [a.get('uri') for a in ann].count(dest)>=2
   checkids.add(n)
  if p['kind']=='study':
   assert hashlib.sha256((proofs/(norm(p['num'][0])+'-new.jpg')).read_bytes()).hexdigest() in got
   assert 19 in [a.get('page') for a in ann]
  if p['kind']=='film':
   assert hashlib.sha256((proofs/(folio(p['ix'])+'.jpg')).read_bytes()).hexdigest() in got
  assert {0,1,49}.issubset(set(l.get('page') for l in ann)),i
 if i==tot:
  assert all(ann[n-1]['page']+1==index[n] for n in range(1,71))
 if i==20:assert [x.get('page') for x in ann if x.get('page') in range(20,24)]==list(range(20,24))*2
 if i==2:assert [x['page']+1 for x in ann[4:10]]==[s[2] for s in sections]
 if '--quick' not in sys.argv:
  img=pg.get_pixmap(matrix=fitz.Matrix(1.125,1.125),alpha=False)
  pil=Image.frombytes('RGB',(img.width,img.height),img.samples)
  if i==1:
   px=pg.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
   px.save(str(proof/'cover.jpg'),jpg_quality=95)
  pil.save(proof/('%02d.jpg'%i),quality=92)
  if (i-1)%10==0:sheets.append(Image.new('RGB',(3*312,4*236),'#647977'))
  ix=(i-1)%10
  sheets[-1].paste(pil.resize((306,230),Image.Resampling.LANCZOS),((ix%3)*312+3,(ix//3)*236+3))
for i,sheet in enumerate(sheets,1):sheet.save(proof/('proof%d.jpg'%i),quality=93)
assert len(visited)==50 and set(all_links)>=expected and checkids==set(range(1,71))
print('Verified',len(pdf.get_toc()),'bookmarks',sum(visited.values()),'internal links',sum(all_links.values()),'external links')
print(len(fonts),'embedded fonts, top-level pages',len(visited),'reached, all',len(checkids),'JPEG files preserved byte for byte')
print(hashlib.sha256(out.read_bytes()).hexdigest(),out.name)
