"""Check navigation, every film cue in the notes, caption decoding and offline behavior."""
from checkview import *
import tempfile,shutil,json
def check(b,src,w,live):
 c=b.new_context(viewport={'width':w,'height':911 if w>=1200 else 763},reduced_motion='reduce')
 p=c.new_page();errors=[];bad=[];net=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('requestfailed',lambda r:bad.append((r.resource_type,r.failure)) if r.failure!='net::ERR_ABORTED' else None)
 p.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
 p.set_default_timeout(17000);p.goto(src.as_uri(),wait_until='load');p.evaluate('document.fonts.ready')
 p.wait_for_function("movie.readyState>=2")
 p.locator('a[href="#shore"]').click()
 if live:
  assert p.locator('video').count()==2
  p.locator('[data-sh="126"]').click()
  p.wait_for_function('seaMovie.readyState>=2 && Math.abs(seaMovie.currentTime-5.29)<1.13')
  p.evaluate('seaMovie.pause()')
  assert p.evaluate("movie.paused && !seaMovie.error && seaMovie.videoWidth===3840 && seaMovie.duration===12")
  p.evaluate("seaMovie.textTracks[0].mode='showing'")
  p.wait_for_function("seaMovie.textTracks[0].cues?.length===5")
  for f in (224,1):
   p.locator('[data-sh="'+str(f)+'"]').click()
   p.wait_for_function("!seaMovie.paused && !seaMovie.seeking && seaMovie.readyState>=2 && Math.abs(seaMovie.currentTime-"+str(f/24)+")<1.2")
   assert p.locator('.shMark[aria-current="true"]').count()==1
   p.evaluate('seaMovie.pause()')
  p.evaluate('seaMovie.play()');p.evaluate('movie.play()')
  p.wait_for_function('seaMovie.paused && !movie.paused')
  p.evaluate('movie.pause()')
  assert p.locator('#seaError').is_hidden()
  for k in p.locator('.seaCaption a').evaluate_all('a=>a.map(e=>e.getAttribute("href"))'):assert (src.parent/k).is_file()
 else:
  assert p.locator('.alongshore img').count()==1
  p.wait_for_function("document.querySelector('.alongshore img').naturalWidth>800")
 p.evaluate("document.querySelector('#shore').scrollIntoView()")
 if w in (320,1392):p.screenshot(path=str(R/'previews'/f'shore-notes{w}.jpg'),quality=85)
 false=[]
 for item in p.locator('.fold').all():
  item.locator('summary').click()
  q=p.evaluate('[document.documentElement.scrollWidth,window.innerWidth]')
  if q[0]>q[1]:false.append([item.locator('summary').inner_text(),q])
 assert not false,false
 assert p.locator('.prompt p').count()==8
 assert p.locator('.prompt h3').inner_text()=='Realism review'
 assert p.locator('.prompt em').count()==2
 assert p.locator('.assets a').count()>=39
 assert p.locator('.shMark').count()==(3 if live else 0)
 for f in (717,812,965):
  p.locator('.readMark[data-cue="'+str(f)+'"]').click()
  p.wait_for_function(f'!movie.seeking && movie.readyState>=2 && frame==={f}')
  assert p.evaluate('Math.floor(movie.currentTime*24)+1')==f
 print(w,'external',len(net),'errors',errors,'failed',bad,'guide OK',flush=True)
 assert not errors and not bad and not net
 c.close()
if __name__=='__main__':
 live='live' in sys.argv
 with tempfile.TemporaryDirectory(dir=R/'guide') as folder:
  if live:src=R.parent/'outputs'/'Sutro-Baths-companion.html'
  else:
   src=Path(folder)/'test.html'
   shutil.copy2(R/'guide'/'interim.html',src)
   for fld in ('Previews','Stills'):(src.parent/fld).symlink_to(R.parent/'outputs'/fld)
  with sync_playwright() as pw:
   b=pw.chromium.launch(headless=True,args=['--disable-gpu','--no-sandbox','--disable-dev-shm-usage'])
   for w in (1392,1078,820,413,320):check(b,src,w,live)
   b.close()
