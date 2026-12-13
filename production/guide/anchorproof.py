"""Check the deep link to a comparison, including its return trip to the same exposure."""
from pathlib import Path
import sys, tempfile, shutil
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
out=D.parents[1]/'outputs'
final='final' in sys.argv
with sync_playwright() as pkg,tempfile.TemporaryDirectory(dir=D) as folder:
 folder=Path(folder)
 pth=out/'Sutro-Baths-companion.html'
 if not final:
  pth=folder/'trial.html'
  for sub in ('Stills','Previews'):(folder/sub).symlink_to(out/sub)
  shutil.copy(D/'interim.html',pth)
 b=pkg.chromium.launch(headless=True,args=['--disable-gpu','--no-sandbox','--disable-dev-shm-usage'])
 for width in (1344,442,391,320):
  errors=[]
  p=b.new_page(viewport={'width':width,'height':791},reduced_motion='reduce')
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_default_timeout(12000)
  p.goto(pth.as_uri()+'#compare-clock')
  p.wait_for_function("""movie.readyState>=2 && $('onscreen').open && $('retFilm').dataset.cue==='965' &&
   !$('retFilm').disabled && $('takes').getBoundingClientRect().top < 235""")
  p.evaluate('document.fonts.ready')
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1 && Math.abs($('takes').getBoundingClientRect().top)<245")
  for first,second in [('retNext','retSpeed'),('retSpeed','retStamp')]:
   left,right=[p.locator('#'+k).bounding_box() for k in [first,second]]
   assert left['x']+left['width']<right['x'] or left['y']+left['height']<=right['y'],(width,left,right)
  p.locator('#retNext').click()
  p.locator('#retFilm').click()
  p.wait_for_function('movie.readyState>=2&&!movie.seeking&&frame===966')
  assert p.evaluate("movie.paused && Math.floor(movie.currentTime*24)===965")
  if final:
   p.evaluate("location.hash='compare-dive'")
   p.wait_for_function("!$('retFilm').disabled && $('retFilm').dataset.cue==='424'")
   p.locator('#retFilm').click()
   p.wait_for_function('movie.readyState>=2&&!movie.seeking&&frame===424')
   for tag,frame in [('tram',261),('breakwater',101)]:
    p.evaluate("tag=>location.hash='compare-'+tag",tag)
    p.wait_for_function(f"!$('retFilm').disabled && $('retFilm').dataset.cue==={str(frame)!r} && $('retFilm').dataset.chapter==='shore'")
    p.locator('#retFilm').click()
    p.wait_for_function(f"$('seaMovie').paused&&!$('seaMovie').seeking&&$('seaMovie').readyState>=2&&Math.floor($('seaMovie').currentTime*24)==={frame-1}")
    assert p.evaluate("movie.paused && frame===424")
  assert not errors,errors
  print(width,'anchor, controls & playhead target passed.',flush=True)
  p.close()
 b.close()
