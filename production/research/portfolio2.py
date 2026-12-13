from collect2 import *
DD=D/'supplement';DD.mkdir(exist_ok=True)
def fetch(t):
 key=t['site']+'%02d'%t['j']
 path=DD/(key+'.jpg')
 if path.exists():return 1
 try:
  r=requests.get(t['src'],timeout=12,headers={'User-Agent':'Sutro Baths historical reconstruction, visual research'})
  r.raise_for_status()
  im=Image.open(io.BytesIO(r.content))
  im=im.convert('RGB')
  im.thumbnail((1024,1024))
  im.save(path,quality=96)
  return 1
 except Exception as e:
  print('miss',key,str(e)[:62],flush=True)
  return 0
 finally:sleep(.44)
if __name__=='__main__':
 import sys
 for k in (sys.argv[1:] or ['cliff','build','booklet','cross']):
  s=records(k)
  (D/(k+'-sources.json')).write_text(json.dumps(s,ensure_ascii=False,indent=1))
  with ThreadPoolExecutor(2) as ex:res=list(ex.map(fetch,s))
  print(k,sum(res),len(s),flush=True)
