"""One offline file with short captions, licensed fonts, 72 real camera views and 13 cards."""
import json,io,sys,shutil,base64
from pathlib import Path
from jinja2 import Environment,FileSystemLoader
from markupsafe import Markup
from PIL import Image
from catalog import HERE,root,out,catalogue
ASSETS=HERE/'imgs'
GUIDE=root/'guide'
def enc(data):
 return base64.b64encode(data).decode('ascii')
def uri(filename):
 p=Path(filename);mime='font/woff2' if p.suffix=='.woff2' else 'image/webp'
 return f'data:{mime};base64,'+enc(p.read_bytes())
def rawjs(data):
 return Markup(json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
def proofpic(f,w):
 p=root/'previews'/'viewR'/f'{f:04}.jpg'
 im=Image.open(p)
 im.thumbnail((w,w),Image.Resampling.LANCZOS)
 out=io.BytesIO()
 im.save(out,'WEBP',quality=80,method=3)
 return 'data:image/webp;base64,'+enc(out.getvalue())
def bake(trial=False):
 key='Sutro-Baths-stereoscope.html'
 target=HERE/('proof.html' if trial else key)
 data=catalogue()
 imgs={}
 for i in data:
  k=i['k'];isframe=bool(i['frame'])
  if isframe and trial:
   img=proofpic(i['frame'],1040)
   for a in range(9):imgs[k+'-'+str(a)]=img
   imgs[k+'-thumb']=proofpic(i['frame'],282)
  else:
   v=list(range(9)) if isframe else (0,1,'full')
   for a in [*v,'thumb']:
    code=k+'-'+str(a)
    imgs[code]=uri(ASSETS/(code+'.webp'))
    if a=='thumb':continue
    with Image.open(ASSETS/(code+'.webp')) as im:
     if isframe:assert im.size==(1920,1080)
     elif a=='full':assert im.width==2240
     else:assert im.width==1360
 if not trial:
  assert len(set(imgs.values()))==len(imgs)==132
  assert len(json.loads((HERE/'hashes.json').read_text()))==8
 env=Environment(loader=FileSystemLoader(str(HERE)),autoescape=True,lstrip_blocks=True,trim_blocks=True)
 font={k:uri(GUIDE/'type'/(k+'.woff2')) for k in ('osw','bask')}
 licenses='\n'.join((root/'assets'/k).read_text() for k in ['librebaskerville_ofl.txt','oswald_ofl.txt'])
 head=Markup('<!--\nEmbedded font licenses\n'+licenses.replace('--','- -')+'\n-->')
 icon=Markup((GUIDE/'fanlight.svg').read_text().replace('#ebbf7b','currentColor'))
 page=env.get_template('eye.html').render(guide='Sutro-Baths-companion.html',logo=icon,
    license=head,fonts=font,info=rawjs(data),payload=rawjs(imgs),test=trial)
 target.write_text(page)
 print(target.name,len(imgs),'assets',target.stat().st_size,'bytes',flush=True)
if __name__=='__main__':bake('trial' in sys.argv)
