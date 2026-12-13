"""Exercise the offline stereoscope at desktop and phone sizes, including the actual eye imagery."""
from thumb import *
from hashlib import sha256
from time import perf_counter
from urllib.parse import urlparse
from tempfile import TemporaryDirectory
proof='final' not in sys.argv
bin='master' in sys.argv
def ready(p,ex=None):
 p.wait_for_function("ready && box.getAttribute('aria-busy')==='false' && byId('notice').hidden && byId('image').dataset.current.startsWith(k+'-')")
 if ex: assert p.evaluate('k')==ex
def check(browser,w,h,full=False):
 c=browser.new_context(viewport=dict(width=w,height=h),device_scale_factor=1,accept_downloads=True,reduced_motion='reduce')
 p=c.new_page();errors=[];network=[]
 p.on('pageerror',lambda e:errors.append(str(e)[:280]))
 p.on('console',lambda m:errors.append(m.text[:140]) if m.type=='error' else None)
 p.on('request',lambda r:network.append(r.url[:160]) if r.url.startswith(('http:','https:')) else None)
 p.set_default_timeout(12000)
 p.goto(base.as_uri()+'#F414',wait_until='load')
 p.evaluate("document.fonts.ready")
 ready(p,'F414')
 def metrics():
  return p.evaluate("""()=>{
  const dim=[document.body.scrollWidth,innerWidth,document.body.scrollHeight];
  const cuts=['#title','#console','.modes','.choices','aside','#date','.bar','.nav','.signature','#instruction'].filter(q=>{let a=document.querySelector(q);return a.scrollWidth>a.clientWidth+3});
  const order=byId('console').getBoundingClientRect(),screen=byId('image').getBoundingClientRect();
  const s=byId('number').textContent;
  return {dim,cuts,s,ok:order.height>30&&screen.width>82&&screen.height>82}
 }""")
 def fit():
  m=metrics()
  assert m['dim'][0]==w and not m['cuts'] and m['ok'],(w,m)
 def press(sel):
  p.locator('#'+sel).click();ready(p)
  fit()
 def pixels():
  return p.evaluate("""()=>{const el=byId('image');let a=document.createElement('canvas');a.width=138;a.height=87;const x=a.getContext('2d');x.drawImage(el,0,0,138,87);
   const b=x.getImageData(0,0,138,87).data;let k=0;
   for(let i=0;i<b.length;i+=7)k=(k*37+b[i])%71981789;
   return [k,el.width,el.height]}""")
 p.locator('#help').click();assert p.locator('#instructions').is_visible()
 p.keyboard.press('Escape');assert not p.locator('#instructions').is_visible()
 p.keyboard.press('Period')
 assert p.evaluate('lens')==5
 p.keyboard.press('Comma');p.keyboard.press('ArrowRight');ready(p,'F456')
 p.locator('#slider').fill('8');assert p.evaluate('lens')==8
 press('centre');assert p.evaluate('lens')==4
 p.keyboard.press('f');assert p.evaluate('zoom')
 dim=p.evaluate("(()=>{const q=byId('image').getBoundingClientRect();return [q.width,q.height]})()")
 assert abs(dim[0]-w)<1 and h-90<dim[1]<h
 p.keyboard.press('Escape');assert not p.evaluate('zoom')
 press('pair');q=pixels();assert q[1]==(2080 if proof else 3840)
 p.locator('#slider').fill('36');assert p.evaluate('fit')==36
 press('swap');v=pixels()
 if not proof:assert v[0]!=q[0]
 press('tint');q=pixels();press('swap');v=pixels()
 if not proof:assert v[0]!=q[0]
 press('detail')
 press('previous');ready(p,'F414')
 press('related');ready(p,'P33');assert len(p.locator('#roll button').all())==13
 p.locator('#image').click();ready(p)
 assert p.evaluate('lens')==1
 press('whole');a=pixels()
 assert a[1]==2240
 press('large');p.keyboard.press('Escape');press('detail')
 eye=pixels();press('left');assert pixels()[0]!=eye[0]
 press('tint');a=pixels();press('swap');assert pixels()[0]!=a[0]
 press('swap')
 press('pair');c1=pixels();press('swap');assert pixels()[0]!=c1[0] and c1[1]==2720
 press('swap')
 press('whole')
 with p.expect_download() as cx:p.locator('#save').click()
 d=cx.value
 assert d.path().read_bytes()[:6]==b'\x89PNG\r\n' and d.suggested_filename=='Sutro-Baths-LOC-1s10733-whole-card.png'
 press('related');ready(p,'F414')
 assert p.evaluate("byId('detail').getAttribute('aria-pressed')==='true'")
 if full:
  totals=set()
  for ix in range(21):
   key=p.evaluate('items['+str(ix)+'].k')
   p.evaluate('pick("'+key+'")');ready(p,key)
   fit()
   fp=ix<8
   if fp:
    count=9
    p.evaluate("config(0)")
    photos=[]
    for n in range(count):
     p.evaluate(f'position({n})');photos.append(pixels()[0])
    if not proof:assert len(set(photos))==9
   else:
    p.evaluate("config(0)");p.evaluate('position(0)');a=pixels();p.evaluate("position(1)")
    assert pixels()[0]!=a[0]
    p.evaluate('config(3)');assert pixels()[1]==2240
   for m in [0,1,2]:
    p.evaluate(f'config({m})');fit()
    q=pixels()
    assert q[0]>0
    totals.add(q[0])
   p.evaluate('config(0)')
  assert len(totals)>=49
  p.evaluate('pick("F50")');ready(p,'F50')
  p.evaluate("window.scrollTo(0,0)")
  catch(p,'bench-'+str(w))
  p.evaluate('pick("P38")');ready(p,'P38')
  p.evaluate('config(2)');catch(p,'glass-'+str(w))
 print('OK',w,h,p.evaluate("k"),len(network),errors,flush=True)
 assert not network and not errors
 c.close()
if __name__=='__main__':
 with sync_playwright() as pw:
  browser=pw.chromium.launch(headless=True,args=['--disable-dev-shm-usage','--disable-gpu','--no-sandbox'])
  for w,h in [(1392,968),(1024,768),(954,801),(754,968),(375,812),(320,690)]:
   check(browser,w,h,w in [1392,375])
  browser.close()
