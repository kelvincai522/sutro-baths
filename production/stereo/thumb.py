from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
here=Path(__file__).resolve().parent
base=here/'proof.html' if 'final' not in sys.argv else here/'Sutro-Baths-stereoscope.html'
def catch(page,slug):
 page.wait_for_function("document.querySelector('#glass').getAttribute('aria-busy')==='false'")
 page.evaluate('document.fonts.ready')
 page.wait_for_timeout(120)
 page.screenshot(path=str(here/(slug+'.png')),full_page=True)
 vals=page.evaluate("""()=>[byId('image').dataset.current,document.body.scrollWidth,document.body.scrollHeight,byId('image').width,byId('image').height,Math.round(box.getBoundingClientRect().height)]""")
 print(slug,*vals,flush=True)
if __name__=='__main__':
 with sync_playwright() as pw:
  b=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
  p=b.new_page(viewport=dict(width=1432,height=928),device_scale_factor=1)
  p.on('pageerror',lambda e:print('error',str(e)[:230]))
  p.on('console',lambda msg:print(msg.type,msg.text[:144]) if msg.type in ['error','warning'] else None)
  p.goto(base.as_uri(),wait_until='load');catch(p,'desk')
  p.locator('#photos').click();catch(p,'cards')
  p.locator('#pair').click();catch(p,'pair')
  for width,height in [(1010,678),(780,1024),(390,844),(320,695)]:
   p.set_viewport_size(dict(width=width,height=height));catch(p,'pair'+str(width))
   p.locator('#detail').click();catch(p,'hist'+str(width))
   p.locator('#renders').click();catch(p,'render'+str(width))
   p.locator('#photos').click();p.locator('#pair').click()
  b.close()
