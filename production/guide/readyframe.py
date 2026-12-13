"""Check the film can receive a specific frame from an open stereoscope."""
from checkview import *
from videocheck import step
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--disable-gpu','--no-sandbox','--disable-dev-shm-usage'])
 ref=(R.parent/'outputs/Sutro-Baths-companion.html').as_uri()
 for w in [1392,375]:
  ctx=b.new_context(viewport={'width':w,'height':920},reduced_motion='reduce')
  errs=[]
  page=ctx.new_page()
  page.on('pageerror',lambda e:errs.append(str(e)))
  page.on('requestfailed',lambda q:errs.append((str(q.url)[-35:], q.failure)))
  page.set_default_timeout(12000)
  page.goto(ref+'#frame-414',wait_until='load')
  page.wait_for_function('movie.readyState>=2')
  step(page,414)
  for q in [727,456,930,1440,50,319,824]:
   page.evaluate('n=>location.hash="frame-"+n',q)
   page.wait_for_function(f'frame==={q}')
   step(page,q)
  print(w,page.evaluate('movie.videoWidth'),list(set(errs)))
  # Media seeks abandon requests for the old range even after the seek succeeds.
  assert all(isinstance(item, tuple) and item[0].endswith(".mp4") and item[1]=="net::ERR_ABORTED" for item in errs)
  assert page.evaluate("movie.error===null && movie.readyState>=2")
  ctx.close()
 b.close()
