from checkview import *
from tempfile import TemporaryDirectory
from shutil import copy2
def setup(reel):
 if reel=='live':return R.parent/'outputs'/'Sutro-Baths-companion.html'
 t=TemporaryDirectory(dir=R/'guide')
 persistent.append(t)
 s=Path(t.name)
 preview=reel in ('trial','early')
 filename='interim.html' if preview else 'Sutro-Baths-companion.html'
 copy2(R/'guide'/filename,s/filename)
 (s/'Stills').symlink_to(R.parent/'outputs'/'Stills')
 (s/'Previews').mkdir()
 if not preview:
  (s/'Sutro-Baths-4K.mp4').symlink_to(R/'edit'/'qc-play4K.mp4')
 else:
  initial=R/'edit'/'qc-screen720.mp4' if reel=='trial' else R/'edit'/'Sutro-Baths-Screening.mp4'
  (s/'Previews'/'Sutro-Baths-Screening.mp4').symlink_to(initial)
 return s/filename
def step(page,f):
 page.wait_for_function('!movie.seeking && movie.readyState >= 2')
 v=page.evaluate('[frame,chapter,movie.currentTime,caption.track.mode]')
 print('step',v,flush=True)
 assert v[0]==f and int(v[2]*24.)+1==f
def check(pg,width,source):
 pg.set_default_timeout(8500)
 pg.wait_for_function('movie.readyState>=2')
 isearly=source in ('trial','early')
 code='720p' if isearly else '4K'
 assert code in pg.locator('#format').inner_text()
 assert not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth')
 assert pg.evaluate('!document.querySelector(".filmtools").hidden')
 assert pg.locator('.res:visible').count()==1
 assert pg.evaluate("caption.track.mode==='disabled'"),pg.evaluate('caption.track.mode')
 pg.locator('#sounds').click()
 pg.wait_for_function("caption.readyState>=2")
 assert pg.evaluate("caption.track.mode==='showing' && caption.track.cues.length===18")
 pg.locator('.indexed .goto').nth(3).click()
 step(pg,449)
 pg.wait_for_function("caption.track.activeCues.length===1")
 assert 'Bubbles' in pg.evaluate("caption.track.activeCues[0].text")
 pg.locator('#nextFrame').click()
 step(pg,450)
 pg.keyboard.press('Period')
 step(pg,451)
 pg.locator('#priorFrame').click()
 step(pg,450)
 pg.keyboard.press('Comma')
 step(pg,449)
 pg.evaluate("window.scrollTo(0,0)")
 pg.wait_for_timeout(230)
 src='screening' if isearly else 'direct'
 png(pg,'checked-'+src+'-'+str(width))
 if not isearly:
  assert pg.evaluate("movie.videoWidth===3840 && movie.videoHeight===2160")
  pg.locator('#edition4').click()
  pg.wait_for_function("!movie.seeking && movie.readyState>=2")
  assert pg.evaluate("caption.track.mode==='showing' && caption.track.activeCues.length===1")
  step(pg,449)
 pg.locator('#sounds').click()
 assert pg.evaluate("caption.track.mode==='disabled'")
 pg.evaluate('gotoFrame(1440)');step(pg,1440)
 assert pg.locator('#nextFrame').is_disabled()
 pg.evaluate('gotoFrame(1)');step(pg,1)
 assert pg.locator('#priorFrame').is_disabled()
 pg.evaluate("movie.play()")
 pg.wait_for_function("movie.currentTime>=.52")
 pg.keyboard.press('Period');pg.wait_for_function('!movie.seeking && movie.readyState>=2')
 assert pg.evaluate('movie.paused')
 pos=pg.evaluate('frame');pg.keyboard.press('Comma');step(pg,pos-1)
 print('Good',source,width,'source',pg.evaluate("movie.videoWidth"),'CC',pg.evaluate("caption.track.mode"),flush=True)
if __name__=='__main__':
 persistent=[]
 with sync_playwright() as pw:
  b=pw.chromium.launch(headless=True,args=['--disable-gpu','--no-sandbox','--disable-dev-shm-usage'])
  for case in sys.argv[1:] or ['trial','mock']:
   file=setup(case)
   for w,h in [(1392,976),(375,812),(320,695)]:
    ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=1,reduced_motion='reduce')
    p=filepage(ctx,file.as_uri())
    check(p,w,case);ctx.close()
  b.close()
