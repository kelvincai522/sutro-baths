"""Test the installed links from the film guide to the stereoscope and back."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
folder=Path(__file__).resolve().parents[2]/'outputs'
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--disable-gpu','--no-sandbox','--disable-dev-shm-usage'])
 for w,h,f in [(1432,955,456),(360,770,727)]:
  ctx=browser.new_context(viewport=dict(width=w,height=h),device_scale_factor=1,reduced_motion="reduce")
  failures=[]
  ctx.on('page',lambda pg:pg.on('pageerror',lambda e:failures.append(str(e))))
  page=ctx.new_page()
  page.goto((folder/'Sutro-Baths-companion.html').as_uri(),wait_until='load')
  page.wait_for_function('movie.readyState>=2')
  with ctx.expect_page() as detail:page.locator('#stereo .album').click()
  second=detail.value
  second.wait_for_load_state('load')
  second.wait_for_function("ready && k==='F50'")
  second.evaluate("pick('F%d')"%f)
  second.wait_for_function("byId('image').dataset.current.startsWith(k+'-') && k==='F%d'"%f)
  second.evaluate("document.fonts.ready")
  if w>500:second.screenshot(path=str(folder.parent/'work/stereo/Water-view.png'),full_page=True)
  with ctx.expect_page() as show:second.locator('#record').click()
  third=show.value
  third.wait_for_load_state('load')
  third.wait_for_function("frame===%d && !movie.seeking && movie.readyState>=2"%f)
  stat=third.evaluate('[movie.videoWidth,movie.currentTime,frame,chapter]')
  assert stat[2]==1+int(stat[1]*24)==f
  assert not failures,failures
  print(w,'Link to',second.url.split('/')[-1],'back to',third.url.split('/')[-1],stat)
  ctx.close()
 browser.close()
