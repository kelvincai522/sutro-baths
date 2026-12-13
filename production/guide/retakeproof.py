"""Confirm individual synchronized frames, keyboard controls, looping, and behavior at the widths of the guide."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
ROOT=Path(__file__).resolve().parents[1]
key='final' in sys.argv
page=ROOT.parent/'outputs'/'Sutro-Baths-companion.html' if key else ROOT/'guide'/'interim.html'
out=ROOT/'guide'/'tests';out.mkdir(exist_ok=True)
def test(browser,width):
 p=browser.new_page(viewport=dict(width=width,height=926),reduced_motion='reduce')
 issues=[]
 p.on('pageerror',lambda e:issues.append(str(e)[:188]))
 p.set_default_timeout(6500)
 p.goto(page.as_uri(),wait_until='load')
 p.evaluate('document.fonts.ready')
 p.locator('#onscreen summary').click()
 widget=p.locator('#takes')
 assert widget.is_visible()
 c=p.locator('#takes [data-detail]').count()
 assert c==(11 if key else c) and c>0
 p.wait_for_selector('#takes .retscope[aria-busy=false]')
 widget.scroll_into_view_if_needed()
 def time():return p.locator('#retStamp').evaluate('o=>o.value')
 def get():return p.locator('#scrubDetail').input_value()
 def checksum():
  return p.evaluate("""()=>[...document.querySelectorAll('#takes canvas')].map(canvas=>{
   const data=canvas.getContext('2d').getImageData(0,0,768,480).data;
   let sum=0;
   for(let i=0;i<data.length;i+=1372)sum=sum*1.0003+data[i];
   return Math.round(sum);
  })""")
 for idx in range(c):
  p.locator(f'[data-detail="{idx}"]').click()
  p.wait_for_selector('#takes .retscope[aria-busy=false]')
  t=time();r=get();a=checksum()
  assert a[0] and a[1] and a[0]!=a[1],a
  p.locator('#retNext').click()
  assert t!=time() and get()!=r and a!=checksum()
  p.locator('#retNext').press('ArrowLeft')
  assert t==time() and get()==r and a==checksum()
  if width==1420 or idx==0:widget.screenshot(path=str(out/f'review{idx}-{width}.jpg'),type='jpeg',quality=94)
  assert widget.evaluate('o=>o.scrollWidth<=o.clientWidth+1')
  p.locator('#scrubDetail').press('End')
  p.locator('#retNext').click()
  assert get()=='0'
  p.locator('#retBack').click()
  assert get()==p.locator('#scrubDetail').get_attribute('max')
  p.locator('#scrubDetail').press('Home')
  assert get()=='0'
  p.locator('#loopDetail').click()
  p.wait_for_function("document.querySelector('#scrubDetail').value!=='0'")
  p.locator('#retSpeed').select_option('1')
  p.locator('#loopDetail').click()
  b=time();p.wait_for_timeout(70);assert b==time()
  assert p.locator('#loopDetail').get_attribute('aria-pressed')=='false'
  assert p.locator('#retFilm').get_attribute('data-cue').isdigit()
  print(width,idx,t,r,a,flush=True)
 p.locator('#loopDetail').click()
 p.locator('#onscreen summary').click()
 p.wait_for_function("document.querySelector('#loopDetail').getAttribute('aria-pressed')==='false'")
 assert not issues,issues
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 p.close()
with sync_playwright() as pkg:
 browser=pkg.chromium.launch(headless=True,args=['--disable-gpu','--no-sandbox','--disable-dev-shm-usage'])
 for width in (1420,390,760,320):
  test(browser,width)
 browser.close()
print('Comparison viewer checks passed.')
