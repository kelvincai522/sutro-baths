"""Descriptive cards for the evidence register. No external lookups on page load."""
import re,json,collections
from parknotes import details,revised
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'research'
G=ROOT/'guide'
OUT=ROOT.parent/'outputs'
def load(key):return json.loads((R/(key+'.json')).read_text())
topics=dict(E='Coast and entrance',H='Pool hall',P='Bathers and events',C='Construction',L='Later years',D='Slides',G='Galleries and details',A='Printed material')
archives={'W':'OpenSFHistory','I':'OpenSFHistory','L':'Library of Congress','N':'National Park Service'}
# The dates here refer to the particular object, not dates within the historical discussion.
dates={2:'1951',4:'Oct 25, 1890',5:'c. 1897',7:'c. 1900',8:'c. 1950',9:'Late 1940s – early 1950s',10:'c. 1930s',11:'1951',12:'1951',13:'c. 1950s',14:'1943',15:'c. 1958',16:'1943',17:'1943',18:'c. 1940',19:'1966',20:'1966',22:'1890',23:'c. 1966',24:'1943',26:'1966',28:'c. 1907',29:'c. 1894–1907',30:'c. 1896–1907',31:'1896–1907',32:'May 1, 1897',33:'May 1, 1897',35:'c. 1896–1907',37:'c. 1896–1907',40:'May 20, 1900',41:'Apr 8, 1900',42:'Apr 8, 1900',43:'May 2, 1900',44:'1960s',45:'1966',46:'Dec 6, 1908',48:'c. 1892',51:'1897',55:'1966',56:'c. 1941',60:'Nov 1, 1966',61:'1966 or later',64:'1966 or later',65:'1966 or later',67:'1966 or later',68:'Nov 1, 1966',69:'1943',70:'1891'}
# A selection tied to particular design decisions.
hot=['N42','N41','N53','N35','N40','N43','W11','W46','I10','W02','W03','I03','I05','W50','I25','I32','W60','W63','W68','W69','N07','N32','N33','N51','L03','L08','L12','I58']
def brief():
 r={}
 for s in (G/'register.txt').read_text().splitlines():
  if not s or s.startswith('#'):continue
  if s.startswith('['):g=s[1];i=0;continue
  i+=1;k=g+('%02d'%i)
  assert k not in r and s[0] in topics
  r[k]=(s[0],s[2:])
 assert collections.Counter(t[0] for t in r)==dict(W=80,I=58,N=70,L=16)
 return r
def author(n):
 if n in range(28,38):return 'W. C. Billington collection'
 if n in range(40,44):return 'D. H. Wulzen collection'
 if 49<=n<=68:return 'Interpretation Negative Collection'
 return 'Park Archives' if n in range(25,70) else 'Golden Gate NRA'
def clean(c):
 x=re.sub(r'\s+',' ',c).strip()
 x=re.sub(r'\( | \)',lambda t:'(' if '(' in t[0] else ')',x)
 x=x.replace('Photographer Unknown ','').replace('W.C. Billington','W. C. Billington').replace('D.H. Wulzen','D. H. Wulzen')
 if x.startswith('(') and x.endswith(')'):x=x[1:-1]
 return x
def formatno(a):
 x=re.sub(r'GGNRA, Park Archives,? *','',a or '').strip()
 x=x.replace('GOGA-','GOGA ')
 if x.startswith('GOGA '):x='GOGA '+'.'.join(x[5:].split())
 if x in ['Golden Gate NRA, Park Archives','Golden Gate National Recreation Area']:x=''
 return x
def archive():
 printed=brief()
 cards={}
 for q in load('west-dates')+load('inside')+load('list')[80:]+load('loc-short'):
  k=q['no'];prefix=k[0]
  assert k in printed and k not in cards and (R/'ref'/(k+'.jpg')).is_file()
  n=int(k[1:])
  t,h=printed[k]
  ref=q['record']
  if prefix=='N':
   a=load('nps')['Results'][n-1]['Asset']
   assert a['AssetID'] in ref
   assert a.get('ConstraintsInformation',{}).get('Constraint')=='Public domain'
   date=revised.get(n,dates.get(n,'Undated'))
   holder=author(n)
   no=formatno(a.get('PhotoCredit'))
   holder,no=details(n,holder,no)
  elif prefix=='L':
   date=q['date'];holder=clean(q['credit']) or 'Prints and Photographs'
   no=ref.rstrip('/').rsplit('/',1)[-1]
  else:
   date=q['date'].replace('circa ','c. ').replace('1897-05001','1897')
   holder=clean(q.get('credit_line') or 'Western Neighborhoods Project')
   no=q.get('credit','')
  year=int((re.findall(r'(?:18|19)\d\d',date)+[0])[0])
  era='Undated' if not year else 'Before 1896' if year<1896 else '1896–1910' if year<1911 else '1911–36' if year<1937 else '1937–65' if year<1966 else '1966 and after'
  hidden=' '.join([k,no,h,date,topics[t],archives[prefix],holder,'Western Neighborhoods Project' if prefix in ['W','I'] else 'Golden Gate GGNRA GOGA Park Archives' if prefix=='N' else 'Prints and Photographs', ' '.join({'N42':['stairs','columns','deck','clock','north','slide','1900'],'N35':['clock','south','deck'],'N41':['columns','swimmers','deck'],'N53':['powerhouse','clock','gallery']}.get(k,[]))])
  if k=='N46':hidden+=' 1908 catalog 1903 printed'
  if k in ('N61','N65'):hidden+=' 1966 fire catalog date uncertain'
  hidden=re.sub(r'\s+',' ',hidden)
  cards[k]=dict(key=k,cat=t,label=h,subject=topics[t],org=archives[prefix],date=date,holder=holder,code=no,href=ref,year=year,era=era,search=hidden,focus=k in hot)
 assert len(cards)==len(set(d['href'] for d in cards.values()))==len(printed)
 from annex import added,coast
 cards.update(added(G,R,topics))
 assert len(cards)==len(set(d['href'] for d in cards.values()))==344
 more=coast(G,R,topics,clean)
 existing={s['code'] for s in cards.values() if s['org']=='OpenSFHistory'}
 assert not existing.intersection(s['code'] for s in more.values())
 cards.update(more)
 assert len(cards)==len(set(d['href'] for d in cards.values()))==380
 from coastline import records
 cards.update(records(G,R,topics))
 assert len(cards)==len(set(d['href'] for d in cards.values()))==453
 return cards
if __name__=='__main__':
 cards=archive()
 print('N',len(cards),'curated',sum(v['focus'] for v in cards.values()))
 for field in ['era','subject','org']:print(field,collections.Counter(v[field] for v in cards.values()))
 for key in ['N42','I01','W01','L03','N69']:print(key,[cards[key][k] for k in ('label','date','code','holder')])
 (G/'catalog.json').write_text(json.dumps(cards,indent=1,ensure_ascii=False))
