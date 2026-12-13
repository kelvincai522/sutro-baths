from checkview import *
from tempfile import TemporaryDirectory
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--disable-gpu','--no-sandbox','--disable-dev-shm-usage'])
 guide=(R/'guide/interim.html') if len(sys.argv)==1 else (R.parent/'outputs/Sutro-Baths-companion.html')
 for w in [1392,1024,820,375,320]:
  ctx=b.new_context(viewport={'width':w,'height':920},reduced_motion='reduce')
  pg=ctx.new_page()
  pg.goto(guide.as_uri(),wait_until='load')
  pg.evaluate('document.fonts.ready')
  pg.locator('#archive').evaluate('e=>e.scrollIntoView()')
  pg.wait_for_function("Array.from(document.querySelectorAll('.album-art img')).every(i=>i.complete && i.naturalWidth>0)")
  pg.wait_for_timeout(130)
  assert pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
  assert pg.evaluate("document.querySelector('.open-album').getBoundingClientRect().right<=window.innerWidth")
  assert (R.parent/'outputs'/pg.locator('.album').first.get_attribute('href')).is_file()
  assert '34 MB' in pg.locator('.album').first.inner_text()
  if pg.locator('#stereo').count():
   assert (R.parent/'outputs'/pg.locator('#stereo .album').get_attribute('href')).stat().st_size>1000000
   pg.locator('#stereo').screenshot(path=str(R/'album'/('stereo-%d.png'%w)))
  pg.locator('.album-row').first.screenshot(path=str(R/'album'/('screen-%d.png'%w)))
  pg.locator('#term').fill('1903 N46')
  assert pg.locator('#results tr').count()==1
  pg.locator('#term').fill('1908 N46')
  assert pg.locator('#results tr').count()==1
  pg.locator('#term').fill('N55')
  assert 'fire inside' in pg.locator('#results').inner_text()
  assert pg.locator('.plate').get_attribute('href')=='Sutro-Baths-photographs.pdf#page=44'
  pg.locator('#clear').click()
  assert pg.locator('#count').inner_text()=='1–10 of 453 records'
  for key,expected in [('SF Memory','1–10 of 69 records'),('National Park Service','1–10 of 71 records'),('New York Public Library','1–2 of 2 records'),('Denver Public Library','1–1 of 1 records')]:
   pg.locator('#org').select_option(key)
   assert pg.locator('#count').inner_text()==expected
   assert pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
  pg.locator('#clear').click()
  for ordering,s in [('dates',1),('recent',-1)]:
   pg.locator('#order').select_option(ordering)
   yr=pg.evaluate('subset.map(a=>a.year)')
   times=[i for i in yr if i]
   assert sorted(times,reverse=s<0)==yr[:len(times)] and len(set(yr[len(times):]))==1 and yr[-1]==0
  pg.locator('#org').select_option('OpenSFHistory')
  assert pg.locator('#count').inner_text()=='1–10 of 174 records'
  pg.locator('#clear').click()
  assert pg.locator('#order').input_value()=='key'
  assert pg.evaluate('subset[0].key')=='N42'
  assert pg.evaluate('subset.filter(x=>x.album).length')==70
  pg.locator('#filters').evaluate('e=>e.scrollIntoView()')
  pg.wait_for_timeout(100)
  if w in (1392,820,320):pg.screenshot(path=str(R/'album'/('index-%d.png'%w)))
  print('Checked',w)
  ctx.close()
 b.close()
