from exposures import negative
"""Join verified full-resolution 16-bit RGB frames, render BT.709 masters and recover frame statistics."""
from pathlib import Path
import os,subprocess as sp,sys,hashlib,datetime,json,time
from dataclasses import dataclass
import argparse
ROOT=Path(__file__).resolve().parents[1]
EDIT=ROOT/'edit'
FRAME_BYTES=3840*2160*6
FPS=24
def verify(f,p,check=True):
 record=json.loads(p.with_suffix('.json').read_text())
 assert record['frame']==f
 assert record.get('time')==('%02d:%02d:%02d:%02d'%(f//86400,(f//1440)%60,(f//24)%60,f%24))
 if record.get('size')==[1280,720]:
  assert p.parent.name in ('R','RX','RT') and record['samples']>=28
  size=1280*720*6
 else:
  assert negative(f,record['src'],record['samples'])
  size=FRAME_BYTES
 if check:
  data=p.read_bytes()
  if len(data)!=size or hashlib.sha256(data).hexdigest()!=record['crc']:
   raise ValueError('Master frame failed check '+str(f))
  return record,data
 if p.stat().st_size!=size:raise ValueError('Incomplete '+str(f))
 return record,None
def filterfmt(w,bits=8,dither='error_diffusion'):
 # Graded SDR code values, full range GBR to video range BT.709. Split phases for 4:2:0 at final resolution.
 f='yuv420p' if bits==8 else 'yuv420p%dle'%bits
 h=w*9//16
 assert w%16==0 and h%2==0
 return f'zscale=w={w}:h={h}:filter=spline36:rangein=full:matrixin=gbr:transferin=bt709:primariesin=bt709:range=limited:matrix=bt709:transfer=bt709:primaries=bt709:chromal=left:dither={dither},format={f},setsar=1/1'
RAW=['-video_size','3840x2160','-pixel_format','gbrp16le','-framerate','24','-f','rawvideo','-i','pipe:0']
def meta(stream):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(stream)]))
def fps(t):return t.num/t.den
def vsize(path):return int(1.e-3*path.stat().st_size)
@dataclass
class Segment:
 start:int=1
 end:int=1440
 folder:str='F'
 options:str=''
 def __post_init__(self):
  self.fs=range(self.start,self.end+1)
  self.length=len(self.fs)
  self.duration=self.length/24.
  self.overrides={}
  if self.options:
   d=json.loads(Path(self.options).read_text())
   for a,b,src in d:
    self.overrides.update({f:src for f in range(a,b+1)})
 def raw(self):
  q=RAW.copy()
  if self.folder in ('R','RX','RT'):q[1]='1280x720'
  return q
 def frame(self,f):
  return ROOT/'digital'/self.overrides.get(f,self.folder)/('%04d.gbr'%f)
 def precheck(self):
  sums=set()
  for f in self.fs:
   r,_=verify(f,self.frame(f),check=False)
   assert r['crc'] not in sums,'Duplicate graded frame '+str(f)
   sums.add(r['crc'])
  print('Verified metadata',len(sums),'unique images',flush=True)
 def feed(self,process,verbose=True):
  t0=time.monotonic()
  for i,f in enumerate(self.fs):
   p=self.frame(f)
   r,data=verify(f,p,check=True)
   process.stdin.write(data)
   if verbose and ((i+1)%96==0 or i+1==self.length):
    print(datetime.datetime.now().isoformat(timespec='seconds'),'frame',f,'throughput %.3ffps'%((i+1)/max(.001,time.monotonic()-t0)),flush=True)
  process.stdin.close()
  rc=process.wait()
  if rc:raise ValueError(f'Transcode failed with status {rc}')
 def ffmpeg(self,args,log):
  cmd=['ffmpeg','-hide_banner','-y','-nostdin','-nostats','-filter_threads','4','-filter_complex_threads','4']+args
  with open(log,'w') as f:
   print(' '.join(cmd),file=f,flush=True)
   with sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.DEVNULL,stderr=f) as p:
    self.feed(p)
 def encode(self,stem,w=3840,preset='slow',crf=14.,nthreads=9,dither='error_diffusion',aqmode=3,aqstrength=.8,tune='film',extra=''):
  self.precheck()
  key=stem
  file=EDIT/(key+'.mp4')
  tmp=file.with_name('.tmp-'+file.name)
  # Control max ref frames for level 5.1 UHD and 4.1 HD.
  level='5.1' if w>1920 else '4.1'
  assert w<=int(self.raw()[1].split('x')[0])
  gop=96
  extra_parms=f'keyint={gop}:min-keyint={gop}:scenecut=0:open-gop=0:aq-mode={aqmode}:aq-strength={aqstrength}:colorprim=bt709:transfer=bt709:colormatrix=bt709:force-cfr=1:ref=4:bframes=3'
  if extra:extra_parms+=':'+extra
  args=self.raw()+['-an','-vf',filterfmt(w,dither=dither),'-c:v','libx264','-pix_fmt','yuv420p','-profile:v','high','-level:v',level,'-preset',preset,'-crf',str(crf),'-threads',str(nthreads),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-chroma_sample_location','left']
  if tune:args.extend(['-tune',tune])
  args.extend(['-x264-params',extra_parms,'-video_track_timescale','24000','-movflags','+faststart',str(tmp)])
  self.ffmpeg(args,ROOT/'logs'/(key+'-encode.log'))
  x=meta(tmp)
  s=x['streams'][0]
  assert (s['width'],s['height'],s['pix_fmt'],s['color_space'])==(w,w*9//16,'yuv420p','bt709')
  assert s['avg_frame_rate']=='24/1'
  assert int(s['nb_frames'])==self.length
  assert abs(float(s['duration'])-self.duration)<.0001
  tmp.replace(file)
  print('Encoded',file.name,'%.1fMbps'%(int(s['bit_rate'])/1e6),self.length,'frames',flush=True)
 def evaluate(self,stem,stride=1,nthreads=4,vmaf=True):
  print('Quality assessment',stem,self.start,self.end,'stride',stride,flush=True)
  p=EDIT/(stem+'.mp4')
  inmeta=meta(p)['streams'][0]
  w=inmeta['width']
  logfile=ROOT/'logs'/(stem+'-quality.log')
  head=f'[1:v]{filterfmt(w)}[ref];'
  args=['-threads',str(nthreads),'-i',str(p)]+self.raw()
  if vmaf:
   model='vmaf_4k_v0.6.1' if w>1920 else 'vmaf_v0.6.1'
   filter_=f'[0:v][ref]libvmaf=n_subsample={stride}:model=version={model}:log_fmt=json:log_path=logs/{stem}-vmaf.json:n_threads={nthreads}:feature=name=psnr|name=float_ssim'
  else:filter_=f'[0:v][ref]psnr=stats_file=logs/{stem}-psnr.txt'
  args+=['-filter_complex',head+filter_,'-an','-f','null','-']
  self.ffmpeg(args,logfile)
  if vmaf:
   report=json.loads((ROOT/'logs'/(stem+'-vmaf.json')).read_text())
   for row in ('vmaf','float_ssim','psnr_y','psnr_cb','psnr_cr'):
    print(row,{k:round(float(x),4) for k,x in report['pooled_metrics'].get(row,{}).items()})
  else:print(logfile.read_text().splitlines()[-1])
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('key')
 ap.add_argument('-s',type=int,default=1)
 ap.add_argument('-e',type=int,default=1440)
 ap.add_argument('--overrides',default='')
 ap.add_argument('-f',default='F')
 ap.add_argument('-w',type=int,default=3840)
 ap.add_argument('--preset',default='slow')
 ap.add_argument('--crf',type=float,default=14.)
 ap.add_argument('--threads',type=int,default=9)
 ap.add_argument('--dither',default='error_diffusion')
 ap.add_argument('--aqmode',type=int,default=3)
 ap.add_argument('--aqstrength',type=float,default=.8)
 ap.add_argument('--tune',default='film')
 ap.add_argument('--encoder',default='')
 ap.add_argument('--test',type=int)
 ap.add_argument('--psnr',action='store_true')
 ap.add_argument('--eval-only',action='store_true')
 a=ap.parse_args()
 seg=Segment(a.s,a.e,a.f,a.overrides)
 if not a.eval_only:seg.encode(a.key,a.w,a.preset,a.crf,a.threads,a.dither,a.aqmode,a.aqstrength,a.tune,a.encoder)
 if a.test or a.psnr:seg.evaluate(a.key,a.test or 1,min(a.threads,6),not a.psnr)
