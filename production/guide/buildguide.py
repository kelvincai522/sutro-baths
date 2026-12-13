"""Consolidate typographic resources, stills, archives and the path in one offline document."""
from content import *
from shore_web import coastdata
import retakes
from archive import *
from subtitles import cc_uri
from jinja2 import Environment,FileSystemLoader,select_autoescape
from markupsafe import Markup,escape
import io,math,sys,base64,functools
from PIL import Image,ImageOps,ImageCms
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib.instancer import instantiateVariableFont
T=G/'type';T.mkdir(exist_ok=True)
A=ROOT/'assets'
P=G/'proofs';P.mkdir(exist_ok=True)
def uri(path,mime=None):
 suffix=Path(path).suffix.lower()
 if not mime:mime={'.woff2':'font/woff2','.jpg':'image/jpeg','.svg':'image/svg+xml','.webp':'image/webp','.mp4':'video/mp4'}[suffix]
 return 'data:'+mime+';base64,'+base64.b64encode(Path(path).read_bytes()).decode()
def typeface(k):
 p=T/(k+'.woff2')
 if not p.is_file():
  f=TTFont(A/(k+'.ttf'))
  f.flavor='woff2';f.save(p)
 return uri(p)
def getfont(k,w=400):
 p=T/(k+str(w)+'.ttf')
 if not p.is_file():
  font=TTFont(A/(k+'.ttf'))
  f=instantiateVariableFont(font,{'wght':w},inplace=True,updateFontNames=False)
  f.save(p)
 return p
def fanlight():
 def pos(x,y):return f'{x:.2f},{y:.2f}'
 def path(pts,z=3):return '<path stroke-width="%g" d="M'%z+' L'.join(pos(*p) for p in pts)+'"/>'
 def a(r,t):return (r*math.sin(t),14-r*.93*math.cos(t))
 s=['<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" class="fanlight" viewBox="-111 -85 222 162" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" fill="none">']
 for r in [100,88,32]:s.append(path([a(r,i*math.pi/60) for i in range(-30,31)],3.52))
 for i in range(-6,7):
  q=i*math.pi/12;s.append(path([a(32,q),a(88,q)],3.3))
  if i<6:s.append(path([a(88,q),a(65,q+math.pi/24),a(88,q+math.pi/12)],2.3))
 s.append(path([(-108,14),(-24,14),(0,-6),(24,14),(108,14)],4.6))
 for i,w in enumerate([97,76,54]):s.append(path([(x,31+16*i+5.5*math.cos(x*math.pi/34)) for x in range(-w,w+1,3)],4.44))
 return ''.join(s)+'</svg>'
def stills():
 items=[]
 for n,(name,alt,f) in enumerate(people,1):
  num=str(n).zfill(2)
  src=OUT/'Stills'/(num+'-'+name.replace(' ','-')+'.jpg')
  p=P/(num+'.jpg')
  if not p.is_file() or p.stat().st_mtime<src.stat().st_mtime:
   im=Image.open(src);assert im.size==(3840,2160)
   im.resize((1600,900),Image.Resampling.LANCZOS).save(p,quality=92,optimize=True,subsampling=0)
  items.append(dict(num=num,title=name,alt=alt,frame=f,time=tc(f),src=uri(p),path=src.relative_to(OUT).as_posix()))
 return items
def cleared():
 for idx,entry in enumerate(pairs):
  e=dict(entry)
  k=e['id']
  ar=Image.open(R/'ref'/(k+'.jpg')).convert('RGB').crop(e['crop'])
  pic=Image.open(G/'photos'/(k+'.jpg'))
  target=pic.height/pic.width
  w=min(ar.width,round(ar.height/target))
  h=round(w*target)
  edition=ImageOps.fit(ar,(w,h),Image.Resampling.LANCZOS,centering=(.5,.42 if k=='N35' else .5))
  edition.save(P/(k+'-old.jpg'),quality=96,optimize=True)
  second=pic.copy()
  second.thumbnail((1780,1880),Image.Resampling.LANCZOS)
  second.save(P/(k+'-new.jpg'),quality=93,subsampling=0,optimize=True)
  e.update(num=str(idx+1).zfill(2),h=pic.height,w=pic.width,old=uri(P/(k+'-old.jpg')),new=uri(P/(k+'-new.jpg')),ar=round(1/target,6))
  yield e
def generate(target=None,basename='Sutro-Baths-4K.mp4',movie2=None,preview=False,screening=False):
 target=Path(target) if target else G/'Sutro-Baths-companion.html'
 from albumpages import pair_album
 records=pair_album(archive());catalog=[records[k] for k in hot]+[v for k,v in records.items() if k not in hot]
 all_links=dict(urls)
 all_links.update({k:r['href'] for k,r in records.items()})
 imgs=stills()
 def ref(code,name):
  u=all_links[code]
  return Markup('<a target="_blank" rel="noopener noreferrer" href="{}">{}</a>').format(u,name)
 def simple_json(row):
  return Markup(json.dumps(row,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
 fs={k:typeface(k) for k in ['osw','bask']}
 env=Environment(loader=FileSystemLoader(str(G)),autoescape=True,trim_blocks=True,lstrip_blocks=True)
 env.globals.update(ref=ref,link=all_links,numref=len(catalog),numhot=len(hot),cat=topics,table=catalog,js=simple_json,asset_uri=uri)
 env.globals.update(optical=lambda k:uri(ROOT/'stereo'/'imgs'/(k+'-thumb.webp')))
 env.filters.update(js=simple_json)
 basefile=(OUT/'Sutro-Baths-prompt.md').read_text().strip().split('\n\n')
 prompt=[Markup(escape(x).replace('*The Way of Water*',Markup('<em>The Way of Water</em>')).replace('*Fire and Ash*',Markup('<em>Fire and Ash</em>'))) for x in basefile[1:]]
 licenses=(A/'librebaskerville_ofl.txt').read_text()+'\n'+(A/'oswald_ofl.txt').read_text()
 license_notice=Markup(('<!--\nEmbedded font licenses\n'+licenses.replace('--','- -')+'\n-->'))
 t=env.get_template('screen.html')
 svg=fanlight()
 (G/'fanlight.svg').write_text(svg.replace('currentColor','#ebbf7b'))
 def size(name):
  q=OUT/name
  if not q.is_file():return ''
  mb=q.stat().st_size/1.e6
  return ('%d MB'%round(mb)) if mb<1000 else ('%.2f GB'%(mb/1000))
 if 'final' in sys.argv:
  for name in (basename,'Sutro-Baths-Western-Shore-4K.mp4','Sutro-Baths-Coast-and-Hall-4K.mp4'):
   if not size(name):raise FileNotFoundError(name)
 page=t.render(retakes=retakes.material(commit=False,final="final" in sys.argv),shore=coastdata(uri),file_size=size,ccdata=cc_uri(),opening=uri((P/'Opening.jpg') if (P/'Opening.jpg').is_file() else ROOT/'previews'/'viewG'/'0001.jpg'),screening=screening,plan=Markup(media_plan()),movie=basename,secondary=movie2,logo=Markup(svg),licenses=license_notice,nav=tracks(),path=state(),prints=imgs,photos=list(cleared()),fonts=fs,rawprompt=prompt,textures=textures(),preview=preview)
 target.write_text(page)
 print(target,target.stat().st_size,flush=True)
if __name__=='__main__':
 if 'media' in sys.argv:
  print([len(x['src']) for x in stills()])
  print([len(x['old'])+len(x['new']) for x in cleared()])
  for k in ('bask','osw'):
   print(k,len(typeface(k)))
   for w in (400,525):getfont(k,w)
 elif 'test' in sys.argv:generate(G/'trial.html','../edit/mux1.mp4','../edit/soundcheck.mp4',True)
 elif 'excerpt' in sys.argv:generate(G/'trial.html','../edit/First-light.mp4','../edit/opening-compact.mp4',True)
 elif 'interim' in sys.argv:generate(G/'interim.html',screening=True)
 elif 'final' in sys.argv:generate(OUT/'Sutro-Baths-companion.html')
 else:generate()
