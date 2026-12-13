"""Use SFMemory.org's public Sutro Baths catalogue to link original records and contributors."""
from sfmemory import *
s=page('Baths','')
index=[]
for a in s.select('a[href^="/Display/"]'):
 src=urljoin(base,a['href']); key=a['href'].split('/')[-1]
 index.append((key,src,' '.join(a.stripped_strings)))
assert len(index)==len(set(k for k,*_ in index))==100
def compact(s):
 return ' '.join(' '.join(s.stripped_strings).split()) if s else ''
def read(k):
 key,src,name=k
 if not (data/(key+'.html')).exists():time.sleep(1.35)
 try:s=page('GaarCard' if key=='sfm001-02164' else key,src)
 except requests.RequestException as e:print(key,type(e).__name__,flush=True);return
 if not s:return
 q=s.select_one('.imgmeta')
 if not q:return
 meta=compact(q.select_one('.imgcitation'))
 date=compact(q.select_one('h2.imgtitle .sub'))
 label=compact(q.select_one('h2.imgtitle'))
 note=compact(q.select_one('div'))
 if not note or not label:return
 return dict(id=key,src=src,date=date,label=label,credit=meta,note=note)
def run():
 res=[]
 dest=p/'memory-source.json'
 misses=0
 for i,k in enumerate(index,1):
  item=read(k)
  if item:res.append(item);misses=0
  else:
   print('Omitted',k[0],flush=True);misses+=1
  if misses>3:break
  if not i%10:print('Checked',i,'in search order.',flush=True)
  temp=dest.with_suffix('.part')
  if res:
   temp.write_text(json.dumps(res,ensure_ascii=False,indent=1));temp.replace(dest)
 print('Sutro subjects',len(res),flush=True)
if __name__=='__main__':run()
