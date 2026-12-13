from pathlib import Path
from playwright.sync_api import sync_playwright
from tempfile import TemporaryDirectory
from urllib.parse import quote
import sys,json,time
root=Path(__file__).resolve().parents[1]
def check(browser,path,filename,duration=6.):
 width=3840 if '4K' in filename else 1280 if 'Screening' in filename else 1920
 uri=(path/filename).resolve().as_uri()
 with TemporaryDirectory(dir=root/'guide') as tmp:
  file=Path(tmp)/'local-view.html'
  file.write_text('<!doctype html><meta charset="utf-8"><title>Playback</title><style>body{margin:0;background:#171719}video{display:block;width:100%}</style><video playsinline preload="auto" src="'+uri+'"></video>')
  ctx=browser.new_context(viewport=dict(width=1280,height=720),device_scale_factor=1.)
  p=ctx.new_page()
  err=[]
  p.on('pageerror',lambda e:err.append(str(e)))
  p.goto(file.as_uri(),wait_until='load')
  p.wait_for_function("document.querySelector('video').readyState>=3")
  m=p.evaluate("""()=>{
    window.v=document.querySelector('video');
    window.ev=[];
    window.ts=[];
    window.fired=0;
    for(const e of ['error','stalled','waiting','ended','pause','playing'])v.addEventListener(e,t=>ev.push([t.type,+v.currentTime.toFixed(4)]));
    let watching=(now,meta)=>{
     window.fired++;
     if (window.fired%6===1)ts.push([meta.presentedFrames,meta.mediaTime,meta.processingDuration,meta.width,meta.height]);
     if(!v.ended)v.requestVideoFrameCallback(watching);
    };
    v.requestVideoFrameCallback(watching);
    return [v.videoWidth,v.videoHeight,v.duration,v.readyState];
  }""")
  print(filename,'loaded',m,flush=True)
  assert m[:2]==[width,width*9//16] and abs(float(m[2])-duration)<.001
  start=time.perf_counter()
  p.evaluate('v.play()')
  p.wait_for_function('v.ended || !!v.error',timeout=int(1000*duration*1.3+20000))
  dt=time.perf_counter()-start
  q=p.evaluate("""()=>{
     const s=v.getVideoPlaybackQuality();
     return {error:v.error?.code||0,total:s.totalVideoFrames,dropped:s.droppedVideoFrames,time:v.currentTime,states:ev,calls:fired,samples:ts,volume:v.volume,muted:v.muted,audio:v.webkitAudioDecodedByteCount||0};
  }""")
  print(filename,'finished in',round(dt,2),'seconds',{k:v for k,v in q.items() if k!='samples'},flush=True)
  (root/'logs'/(filename+'-chromium.json')).write_text(json.dumps(q,indent=1)+'\n')
  assert not err and not q['error'] and abs(q['time']-duration)<.08
  assert q['total']>=(duration*24-1) and q['audio']>0 and q['muted']==False
  assert all(v[3]==width for v in q['samples'])
  ctx.close()
if __name__=='__main__':
 dur=float(sys.argv[1]);videos=[Path(s) for s in sys.argv[2:]]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(headless=True,args=['--autoplay-policy=no-user-gesture-required','--disable-dev-shm-usage','--disable-gpu','--no-sandbox'])
  for v in videos:check(browser,v.parent,v.name,dur)
  browser.close()
