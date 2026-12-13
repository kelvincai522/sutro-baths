from harvest import *
from urllib.parse import urlparse
def parent(address,out,ok):
 p=urlparse(address)
 f=out/(Path(p.path).name+'.html')
 if f.exists():ht=f.read_bytes()
 else:
  ht=get(address).content;f.write_bytes(ht)
 page=BS(ht,'html.parser')
 print(page.title.text[:78],page.find_all('a',href=lambda s:s and 'publicdomain/zero' in s)[:1].__str__()[:100])
 for a in page.select('a[href]'):
  if a['href'].lower().endswith(('.ogg','.wav','.flac')):
   n=Path(a['href']).name
   if not ok(n):continue
   to=out/n
   if not to.exists():
    try:
     dat=get(urljoin(address,a['href'])).content
     if dat[:4] in [b'RIFF',b'OggS',b'fLaC']:to.write_bytes(dat)
    except Exception as e:print(str(e)[:100]);continue
   if to.exists():print(to.name,len(to.read_bytes()))
if __name__=='__main__':
 out=out/'foley'
 for link,ok in [
 ('https://opengameart.org/content/ocean-splash',lambda s:True),
 ('https://spritepilot.com/free-game-assets/sound-effects/movement',lambda s:s.lower().endswith('.wav') and any(w in s.lower() for w in ('water','wood','splash')))]:
  try:parent(link,out,ok)
  except Exception as e:print(e)
