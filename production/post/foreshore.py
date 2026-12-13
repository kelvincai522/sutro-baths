"""Photograph the shore on the same film stock and test the complete twelve-second print."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import sys,subprocess as sp, time,hashlib,json,argparse,shutil
from pathlib import Path
from northlight import ROOT,FOLDER,read,write,exterior
from transfer import Segment,EDIT,FRAME_BYTES
import screenqc,package,sound_captions
import numpy as np,cv2,OpenEXR
sys.path.insert(0,str(ROOT/'guide'))
import shore_web
cv2.setNumThreads(2)
out=ROOT.parent/'outputs'
wav=ROOT/'sound'/'surf'/'prints'/'The western shore.wav'
def digest(p):
 with Path(p).open('rb') as h:
  d=hashlib.sha256()
  for b in iter(lambda:h.read(1<<20),b''):d.update(b)
  return d.hexdigest()
def copycheck(src,dst):
 stage=dst.with_name('.install-'+dst.name)
 shutil.copy(src,stage)
 d=digest(stage)
 assert d==digest(src)
 stage.replace(dst)
 print(dst.name,'SHA256',d,flush=True)
def timecode(f):return f'00:00:{f//24:02d}:{f%24:02d}'
def settings(key,f):
 if key=='Farallon':return ('FARALLON.blend','North from Cliff House',3840,2160,84)
 if key=='StrandCut':
  return ('SURGE.blend' if 244<=f<=279 else 'SHINGLE.blend','North from Cliff House',3840,2160,84)
 cfg={'StrandDay':('SURGE.blend','North from Cliff House',3840,2160,72),
      'TestDry':('DAWN.blend','Tide',3840,2160,116),
      'TestGrey':('GALE.blend','North from Cliff House',1536,864,47)}
 return cfg[key]
def live(key):
 if key not in ('StrandDay','StrandCut','Farallon'):raise ValueError('This reel is for testing only')
def develop(key,f,r='P'):
 src=FOLDER/key/f'{f:04d}.exr'
 if key=='TestDry':src=ROOT/'frames'/'Dawn'/src.name
 if key=='TestGrey':src=FOLDER/'Slate'/src.name
 if not src.is_file() or time.time()-src.stat().st_mtime<2:return 0
 scene,cam,w,h,mn=settings(key,f)
 target=ROOT/'digital'/(key+r)
 target.mkdir(parents=True,exist_ok=True)
 gbr=target/(src.stem+'.gbr')
 met=gbr.with_suffix('.json')
 stamp=src.stat().st_mtime_ns
 jpegs=FOLDER/(key+r)
 jpegs.mkdir(parents=True,exist_ok=True)
 jpeg=jpegs/(src.stem+'.jpg')
 if gbr.exists() and met.exists() and jpeg.exists():
  rec=json.loads(met.read_text())
  if rec['mtime']==stamp and rec['source']==str(src.relative_to(ROOT)) and rec['grade']==r:
   assert gbr.stat().st_size==w*h*6
   return 0
 start=time.perf_counter()
 head=OpenEXR.File(str(src),header_only=True).header()
 assert Path(head['File']).name==scene,(head['File'],scene)
 assert int(head['Frame'])==f and head['Time']==timecode(f)
 assert head['Camera'].startswith(cam)
 samples=int(head['cycles.ViewLayer.samples'])
 assert samples>=mn
 assert np.array_equal(head['dataWindow'][1]+1,[w,h])
 a=read(src)
 assert a.shape==(h,w,3) and np.isfinite(a).all()
 z=exterior(a,f,r);del a
 assert np.isfinite(z).all()
 code=np.uint16(np.clip(z,0.,1.)*65535.+.5)
 pick=np.ascontiguousarray(code.transpose(2,0,1)[[1,2,0]])
 assert pick.dtype==np.dtype('<u2')
 tmp=gbr.with_suffix('.temp')
 with tmp.open('wb') as dest:dest.write(pick.data)
 assert tmp.stat().st_size==w*h*6
 tmp.replace(gbr)
 write(jpeg,z,99)
 report=dict(frame=f,source=str(src.relative_to(ROOT)),scene=scene,mtime=stamp,
   srcHash=digest(src),grade=r,samples=samples,dimensions=[w,h],time=timecode(f),
   crc=hashlib.sha256(pick.data).hexdigest(),elapsed=round(time.perf_counter()-start,2),
   render=head.get('RenderTime'),levels=np.percentile(code[::8,::8],[.1,50,99.9]).round(1).tolist())
 stage=met.with_suffix('.part')
 stage.write_text(json.dumps(report,indent=1)+'\n')
 stage.replace(met)
 print('Shore',f,report['elapsed'],'s',report['levels'],flush=True)
 return 1
class Coast(Segment):
 def precheck(self):
  images=[]
  for f in self.fs:
   p=self.frame(f);m=json.loads(p.with_suffix('.json').read_text())
   scene,cam,w,h,mn=settings(self.folder[:-1],f)
   assert m['time']==timecode(f) and m['frame']==f and m['dimensions']==[3840,2160]
   assert m['scene']==scene and m['samples']>=mn and m['grade']==self.folder[-1]
   original=ROOT/m['source']
   assert original.stat().st_mtime_ns==m['mtime']
   assert p.stat().st_size==FRAME_BYTES
   images.append(m['crc'])
  assert len(set(images))==len(images)
  print('Verified',len(images),'unique native UHD images',flush=True)
 def feed(self,process,verbose=True):
  start=time.perf_counter()
  for i,f in enumerate(self.fs,1):
   p=self.frame(f)
   data=p.read_bytes()
   assert len(data)==FRAME_BYTES and hashlib.sha256(data).hexdigest()==json.loads(p.with_suffix('.json').read_text())['crc']
   process.stdin.write(data)
   del data
   if i%24==0 or i==self.length:print('Transferred',i,f'{i/(time.perf_counter()-start):.2f} fps',flush=True)
  process.stdin.close()
  assert process.wait()==0
def finish(seg,stem,path,full):
 a=seg.start-1;n=seg.length
 assert a>=0 and a+n<=288
 if full:assert a==0 and n==288
 raw=EDIT/(stem+'.mp4')
 assert raw!=path
 tmp=path.with_name('.tmp-'+path.name)
 cc=EDIT/'West.vtt'
 fade1=.12 if a and not full else 0
 fade2=.21 if not full else 0
 filt=f'atrim=start_sample={a*2000}:end_sample={(a+n)*2000},asetpts=PTS-STARTPTS'
 if fade1:filt+=f',afade=t=in:ss=0:ns={round(48000*fade1)}:curve=hsin'
 if fade2:filt+=f',afade=t=out:ss={n*2000-round(48000*fade2)}:ns={round(48000*fade2)}:curve=hsin'
 opts=['ffmpeg','-y','-nostdin','-hide_banner','-nostats','-v','error','-i',str(raw),'-i',str(wav),'-map','0:v:0','-map','1:a:0','-map_chapters','-1','-map_metadata','-1','-c:v','copy','-c:a','aac','-aac_coder','twoloop','-b:a','320k','-ar','48000','-ac','2','-af',filt,'-metadata','title=Sutro Baths | The western shore','-metadata','description=A flight over the breakwater towards Point Lobos. An animated reconstruction of San Francisco around 1900.','-metadata','genre=Animation','-metadata:s:v:0','handler_name=The western shore','-metadata:s:a:0','handler_name=Wind, waves and gulls','-metadata:s:a:0','language=zxx','-disposition:a:0','default','-movflags','+faststart+write_colr','-video_track_timescale','24000','-movie_timescale','24000',str(tmp)]
 if full:
  cc.write_text(shore_web.VTT)
  sound_captions.attach(opts,cc)
  opts[opts.index('handler_name=Sounds and music')]='handler_name=Sounds of the coast'
 sp.run(opts,check=True)
 if full:sound_captions.finalize(tmp,cc)
 package.check(tmp,seg.start,n,fade1,fade2,False,wav)
 tmp.replace(path)
def publish(q):
 key=q.key
 assert 1<=q.start<=q.end<=288
 seg=Coast(q.start,q.end,q.key+q.stock)
 if q.mode=='develop':
  t=time.perf_counter()
  count=sum(develop(key,f,q.stock) for f in seg.fs)
  print('New exposures',count,round(time.perf_counter()-t,2),'seconds')
  return
 if q.mode=='saved':
  live(key)
  seg.precheck()
  for f in seg.fs:
   p=seg.frame(f);v=json.loads(p.with_suffix('.json').read_text())
   assert digest(ROOT/v['source'])==v['srcHash']
   assert digest(p)==v['crc']
  return
 full=seg.start==1 and seg.end==288
 if q.mode=='movie' or q.id:live(key)
 if q.mode=='movie':assert full
 if full:assert q.mode=='movie'
 stem=f'coast-{q.key}-{q.stock}-{q.start}-{q.end}'
 path=EDIT/(shore_web.coast if full else stem+'-view.mp4')
 seg.encode(stem,3840,'slow',q.crf,nthreads=8)
 finish(seg,stem,path,full)
 chosen=[1,30,60,86,104,118,145,161,182,197,218,245,267,283,288] if full else [seg.start,(seg.start+seg.end)//2,seg.end]
 screenqc.screen(path,seg,chosen)
 seg.evaluate(stem,3,nthreads=5)
 if q.id:
  part=ROOT/'screenings'/q.id[0]
  part.mkdir(exist_ok=True,parents=True)
  copycheck(path,part/(q.id[1]+'.mp4'))
 if q.preview:
  live(key);copycheck(path,out/'Previews'/q.preview)
 if full:copycheck(path,out/path.name)
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('mode',choices=['develop','view','movie','saved'])
 parser.add_argument('-k','--key',default='StrandDay')
 parser.add_argument('-s','--start',type=int,default=1)
 parser.add_argument('-e','--end',type=int,default=288)
 parser.add_argument('--stock',choices=['P','T','M'],default='P')
 parser.add_argument('--id',nargs=2)
 parser.add_argument('--crf',type=float,default=15.2)
 parser.add_argument('--preview')
 publish(parser.parse_args())
