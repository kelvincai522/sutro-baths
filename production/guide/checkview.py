from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
slug=sys.argv[1] if sys.argv[1:] else 'plan'
def filepage(context,url):
 p=context.new_page()
 p.on("pageerror",lambda e:print("JS ERROR:",e))
 p.on("console",lambda a:print(a.type,a.text[:161]) if a.type in ['error','warning'] else None)
 p.goto(url,wait_until="load")
 p.evaluate('document.fonts.ready')
 return p
def png(page,stem):
 page.screenshot(path=str(R/'previews'/(stem+'.png')))
if __name__=='__main__':
 with sync_playwright() as pw:
  b=pw.chromium.launch(headless=True,args=['--disable-gpu','--no-sandbox','--disable-dev-shm-usage'])
  if slug=='plan':
   for full in [True,False]:
    w=564 if full else 311
    dir=R/'guide'
    pg=b.new_page(viewport={'width':w,'height':int(w*1056/730+1)})
    (dir/'test.html').write_text('<!doctype html>');pg.goto((dir/'test.html').as_uri())
    pg.set_content('<!doctype html><title>plan</title><style>@font-face{font-family:Oswald;src:url("../assets/osw.ttf");font-weight:200 700} body{margin:0;background:#0d2428}svg{width:100%;height:auto}</style>'+(dir/'plate.svg').read_text())
    pg.evaluate('document.fonts.ready')
    print(pg.evaluate('document.fonts.check("20px Oswald")'))
    png(pg,'plan'+str(w))
