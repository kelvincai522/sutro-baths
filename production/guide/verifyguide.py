from checkview import *
import json,csv,re
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
def run(b,url,w=1360,h=960,nofile=True,full=False,post=''):
 print('Test',w,h,'expecting',('fallback' if nofile else 'films'))
 ctx=b.new_context(viewport={'width':w,'height':h},accept_downloads=True,device_scale_factor=1,reduced_motion='reduce')
 p=ctx.new_page();e=[];net=[];failed=[];cancel=[]
 p.on("pageerror",lambda r:e.append(str(r)[:200]))
 p.on("request",lambda r:net.append(r.url) if r.url.startswith(('http:', 'https:')) else None)
 def events(r):
  row=(r.url.split('/')[-1],r.resource_type,r.failure)
  if r.resource_type=='media' and r.failure=='net::ERR_ABORTED':
   cancel.append(row)
  else:
   failed.append(row)
 p.on("requestfailed",events)
 p.add_init_script("window.decoding=[];window.addEventListener('error',e=>{if(e.target&&e.target.nodeName==='VIDEO')decoding.push(e.target.error?.code)},true)")
 p.goto(url,wait_until='load')
 p.set_default_timeout(9800)
 p.evaluate('document.fonts.ready')
 p.wait_for_function("offline" if nofile else "movie.readyState>=1")
 assert not e,e
 assert p.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
 assert p.evaluate("data.length===453 && pictures.length===12 && viewList.length===11 && path.length===1441")
 print('Mode',p.evaluate("document.getElementById('format').textContent"))
 p.locator('.instructions summary').click()
 assert p.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
 if p.locator('.options a').count():
  assert p.locator('.options a').count()==3
  if 'outputs/' in url:
   for it in ['.options a','.fold a[download]']:
    for href in p.locator(it).evaluate_all('links=>links.map(a=>a.getAttribute("href"))'):
     assert (R.parent/'outputs'/href).is_file()
   assert '()' not in p.locator('.options').inner_text()
  if w>920:p.locator('.instructions').screenshot(path=str(R/'previews'/'download-check.png'))
 p.locator('.instructions summary').click()
 if w>920 and nofile:png(p,'view-independent')
 for ix in [3,9,10,0]:
  p.locator('.indexed .goto').nth(ix).click()
  if not nofile:p.wait_for_function("!movie.seeking && movie.readyState>=2")
  print(ix,p.evaluate("[frame,chapter,document.getElementById('scene-name').textContent,document.getElementById('format').textContent]"))
  assert p.evaluate('ix=>chapter===ix',ix)
 p.locator('#expand-map').click()
 assert p.evaluate("document.body.classList.contains('bigmap')")
 p.locator('.map-mark').nth(5).click()
 assert not p.evaluate("document.body.classList.contains('bigmap')")
 if not nofile:p.wait_for_function("!movie.seeking")
 assert p.evaluate("chapter===5")
 if not nofile:
  assert p.locator('.res:visible').count()==1
  assert p.evaluate("movie.videoWidth===3840 && movie.videoHeight===2160")
  p.locator('#edition4').click()
  p.wait_for_function("!movie.seeking && movie.readyState>=2")
  assert p.evaluate('chapter===5'),p.evaluate('[frame,chapter,movie.currentTime]')
  print(p.evaluate("[movie.videoWidth,movie.duration,frame]"))
  p.evaluate('movie.play()')
  p.wait_for_function('movie.currentTime>24.6')
  p.evaluate('movie.pause()')
  print(p.evaluate("[movie.currentTime,frame,chapter]"))
  assert p.evaluate("Math.abs(frame-1-Math.floor(movie.currentTime*24))<2")
  assert p.evaluate("Math.abs($('movie').duration-60)<.001")
 p.locator('button[data-still="3"]').click()
 p.wait_for_function('document.getElementById("large").naturalWidth>0 && document.getElementById("lightbox").open')
 if full:p.wait_for_function('document.getElementById("large").naturalWidth===3840')
 if w>920:png(p,'view-modal'+post)
 p.keyboard.press('ArrowRight')
 assert p.locator('#large-title').inner_text()=='Through the surface'
 p.locator('#large-film').click()
 if not nofile:p.wait_for_function('!movie.seeking')
 assert p.evaluate('frame===487'),p.evaluate('[frame,movie.currentTime]')
 p.locator('#then').scroll_into_view_if_needed()
 p.locator('[data-pair="1"]').click()
 p.locator('#wipe-mode').check()
 p.locator('[data-case="1"] input').fill('42.1')
 p.evaluate("document.getElementById('then').scrollIntoView()")
 p.wait_for_timeout(160)
 assert p.locator('[data-case="1"]').is_visible()
 if w>920:png(p,'view-wipe'+post)
 p.locator('#wipe-mode').uncheck()
 for k in range(4):
  p.locator('[data-pair="%d"]'%k).click()
  assert p.locator('.study:visible').count()==1
  assert p.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
 p.locator('#priority').check()
 assert p.locator('#count').inner_text()=='1–10 of 28 records'
 p.locator('#clear').click()
 p.locator('#org').select_option('National Park Service')
 assert p.locator('#count').inner_text()=='1–10 of 71 records'
 p.locator('#term').fill('wULzEn')
 assert p.locator('#results tr').count()==4
 p.locator('#term').fill('wulzen clock 1900')
 assert p.locator('#results tr').count()>=1
 p.locator('#term').fill('zzxxqghost')
 assert p.locator('#noitems').is_visible()
 p.locator('#clear').click()
 p.locator('#org').select_option('Cliff House Project')
 assert p.locator('#count').inner_text()=='1–10 of 120 records'
 assert p.locator('#results td a.sub').count()==10
 p.locator('#term').fill('Koch booklet')
 assert p.locator('#count').inner_text()=='1–10 of 17 records'
 p.locator('#clear').click()
 p.locator('#rnext').click()
 assert p.locator('#count').inner_text()=='11–20 of 453 records'
 p.locator('#rback').click()
 if w>=1200:
  with p.expect_download() as info:p.locator('#csv').click()
  item=info.value
  rows=list(csv.reader(item.path().open('r',encoding='utf-8-sig')))
  assert len(rows)==454 and len(set(e[7] for e in rows[1:]))==453
  assert sum(1 for row in rows[1:] if row[9])==120
  print('Export',len(rows)-1,'rows',item.suggested_filename)
 p.locator('.fold').last.locator('summary').click()
 assert p.locator('.prompt p').count()==8
 assert p.locator('.prompt h3').inner_text()=='Realism review'
 assert p.locator('.prompt em').count()==2
 print('Links in file',p.locator('a[href^="https:"]').count(),'failed local assets',len(failed))
 assert not net and not e,(net,e)
 if full and not nofile:
  print('Ranges canceled by a seek or format change',len(cancel),cancel[:1])
  assert len(failed)==0,failed[:5]
  assert p.evaluate('decoding.length===0 && !movie.error && movie.readyState>=2'),p.evaluate('[movie.readyState,decoding]')
 ctx.close()
if __name__=='__main__':
 url=(R.parent/'outputs'/'Sutro-Baths-companion.html').as_uri()
 with sync_playwright() as pw:
  b=pw.chromium.launch(headless=True,args=['--disable-gpu','--no-sandbox','--disable-dev-shm-usage'])
  for w,h in [(1392,950),(375,812)]:
   run(b,url,w,h,'movie' not in sys.argv,True,str(w))
  b.close()
 print('Passed')
