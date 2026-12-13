from pathlib import Path
import json,re,collections
def added(G,R,topics):
 def load(key):return json.loads((R/(key+'.json')).read_text())
 ledger=load('supp-ledger');extra={};sources=[];track=[]
 for s in (G/'supplement.txt').read_text().splitlines():
  if not s or s.startswith('#'):continue
  if s.startswith('['):
   site=s.strip('[]')
   prefix,group={'cliff':('C','Interior'),'booklet':('K','Booklet'),'build':('B','Construction')}[site]
   sources=load(site+'-sources')
   pos=0
   continue
  j,num,t,dt,who,h=s.split('|')
  source=sources[int(j)]
  ident=site+('%02d'%int(j))
  pos+=1
  key=prefix+('%02d'%pos)
  assert source['j']==int(j) and ledger[ident]['ok'] and t in topics
  assert (R/'supplement'/(ident+'.jpg')).is_file()
  link=ledger[ident]['url']
  assert link.startswith('https://cliffhouseproject.com/')
  track.append(ident)
  if site=='booklet':who+=(', ' if who else '')+'Glenn D. Koch collection'
  institution='Cliff House Project'
  dt=dt or 'Undated'
  y0=int((re.findall(r'(?:18|19)\d\d',dt)+[0])[0])
  era='Undated' if not y0 else 'Before 1896' if y0<1896 else '1896–1910' if y0<1911 else '1911–36' if y0<1937 else '1937–65' if y0<1966 else '1966 and after'
  code=group+' '+num
  tags=' '.join([key,code,h,dt,topics[t],institution,who,'Western Neighborhoods Project'])
  extra[key]=dict(key=key,cat=t,label=h,subject=topics[t],org=institution,date=dt,holder=who,code=code,href=link,page=source['page'],year=y0,era=era,search=re.sub(r'\s+',' ',tags),focus=False)
 assert len(extra)==len(set(track))==len(ledger)==120
 return extra

def coast(G,R,topics,clean):
 # A further set of exterior records from the same Western Neighborhoods Project collection.
 data=json.loads((R/'setting.json').read_text())
 text={('T'+n):(cat,desc) for n,cat,desc in [s.split('|') for s in (G/'setting.txt').read_text().splitlines() if s]}
 assert set(text)=={s['no'] for s in data}
 out={}
 for i,v in enumerate(data,1):
  key='T%02d'%i
  raw=v['no'];t,h=text[raw]
  assert (R/'setting'/(raw+'.jpg')).is_file() and t in topics
  u=v['record'];code=v['credit']
  assert u.startswith('https://opensfhistory.org/Display/') and u.endswith('/'+code+'.jpg')
  who=clean(v['credit_line']) or 'Western Neighborhoods Project'
  archive='OpenSFHistory'
  dt=v['date'].replace('circa ','c. ')
  y=int((re.findall(r'(?:18|19)\d\d',dt)+[0])[0])
  assert 1888<=y<=1966
  era='Before 1896' if y<1896 else '1896–1910' if y<1911 else '1911–36' if y<1937 else '1937–65' if y<1966 else '1966 and after'
  tags=' '.join([key,code,h,dt,topics[t],archive,who,'Western Neighborhoods Project'])
  out[key]=dict(key=key,cat=t,label=h,subject=topics[t],org=archive,date=dt,holder=who,code=code,href=u,year=y,era=era,search=re.sub(r'\s+',' ',tags),focus=False)
 assert len(out)==36
 return out
