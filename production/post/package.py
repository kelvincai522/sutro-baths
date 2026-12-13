"""Encode the uncompressed print master, retain the exact 24/1 timestamps, and check the mux."""
from transfer import *
import sound_captions
CAPTIONS=ROOT/'guide'/'hall.vtt'
import shlex,struct,math
from cues import *
from statistics import mean
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
import pyloudnorm as pyln
import soxr,soundfile as sf
from scipy.signal import correlate
SAMPLE=48000
MIX=ROOT/'sound'/'tracks'/'edit'/'Sutro-Baths-stereo.wav'
PROBE=['ffprobe','-v','error']
def db(y):
 return np.round(20.*np.log10(np.maximum(abs(y),1e-10)),3)
def movieinfo(p):
 return json.loads(sp.check_output(PROBE+['-show_streams','-show_chapters','-show_format','-of','json',str(p)]))
def ptscheck(p,count):
 data=sp.check_output(PROBE+['-select_streams','v:0','-show_packets','-show_entries','packet=pts,dts,duration,flags,size','-of','json',str(p)])
 tab=json.loads(data)['packets']
 assert len(tab)==count
 pts=sorted(int(row['pts']) for row in tab)
 assert pts==list(range(0,count*1000,1000))
 dts=[int(row['dts']) for row in tab]
 assert np.all(np.diff(dts)==1000)
 assert all(int(row['duration'])==1000 for row in tab)
 key=[int(f['pts'])//1000 for f in tab if 'K' in f['flags']]
 b=np.asarray([int(v['size']) for v in tab])
 rate=np.convolve(b,np.ones(min(24,count)),mode='valid')*8.e-6
 print('Video %d frames  min %d B  largest %.2f MB  max 1s %.2f Mb/s  %d keyframes'%(len(tab),b.min(),b.max()/1e6,rate.max(),len(key)))
 return dict(count=len(tab),keys=key,peak1s=round(float(rate.max()),3))
def audioCheck(p,start,n,master=MIX,fadein=0.,fadeout=0.):
 raw=sp.check_output(['ffmpeg','-hide_banner','-v','error','-xerror','-i',str(p),'-map','0:a:0','-f','f32le','-ac','2','-ar','48000','-'])
 a=np.frombuffer(raw,dtype='<f').reshape(-1,2)
 assert len(a)>=n and len(a)<=n+1024
 a=a[:n]
 original,sr=sf.read(master,dtype='float32',always_2d=True)
 assert sr==SAMPLE
 y=original[start:start+n].copy()
 assert len(y)==len(a) and np.isfinite(a).all()
 if fadein:
  k=round(fadein*SAMPLE);y[:k]*=np.sin(np.linspace(0,np.pi*.5,k))[:,None]**2
 if fadeout:
  k=round(fadeout*SAMPLE);y[-k:]*=np.cos(np.linspace(0,np.pi*.5,k))[:,None]**2
 m=pyln.Meter(sr)
 peak=soxr.resample(a,sr,4*sr,quality='VHQ')
 tp=db(np.max(abs(peak),axis=0))
 lu=float(m.integrated_loudness(a))
 print('Audio %d samples  %.3f LUFS  peak '%(len(a),lu),tp.tolist(),' dBTP')
 if n==60*SAMPLE:
  assert -17.2<lu<-16.25
 assert tp.max()<-.47
 corrs=[]
 for s in range(0,n,sr):
  if (n-s)<.35*sr:break
  t=min(n-s,sr)
  for j in range(2):
   r=y[s:s+t,j];q=a[s:s+t,j]
   k=int(np.argmax(correlate(r,q))-t+1)
   assert k==0,'Audio timing at %.1fs has shifted by %d samples'%(s/SAMPLE,k)
   corrs.append(float(np.corrcoef(r,q)[0,1]))
 print('Sync through the full duration within a sample  min correlation %.6f  average %.6f'%(min(corrs),mean(corrs)))
 assert min(corrs)>.967
 return dict(true_peak=tp.tolist(),integrated=round(lu,3),min_correlation=round(min(corrs),7),original_file=master.name)
def atoms(path):
 keys=[]
 with open(path,'rb') as stream:
  while (h:=stream.read(8)):
   n,tag=struct.unpack('>I4s',h)
   if n==0:break
   if n==1:
    n=struct.unpack('>Q',stream.read(8))[0];stream.seek(n-16,1)
   else:stream.seek(n-8,1)
   keys.append(tag)
 print('Top-level boxes',b' | '.join(keys).decode())
 assert keys.index(b'moov')<keys.index(b'mdat')
def check(p,first=1,n=1440,fadein=0.,fadeout=0.,chap=True,master=MIX):
 data=movieinfo(p)
 v=next(r for r in data['streams'] if r['codec_type']=='video')
 a=next(r for r in data['streams'] if r['codec_type']=='audio')
 assert v['width'] in (3840,1920,1280) and v['height']==v['width']*9//16
 assert v['avg_frame_rate']==v['r_frame_rate']=='24/1'
 assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
 assert v['color_range']=='tv' and v['color_space']==v['color_primaries']==v['color_transfer']=='bt709'
 assert v['time_base']=='1/24000'
 assert int(v['nb_frames'])==n
 assert a['codec_name']=='aac' and int(a['sample_rate'])==SAMPLE and a['channels']==2
 assert int(a['duration_ts'])==2000*n
 for it in [v,a,data['format']]:
  assert float(it['start_time'])==0.
  assert abs(float(it['duration'])-n/24.)<.0011
 if chap:
  assert len(data['chapters'])==len(marks)
  for r,(f,label) in zip(data['chapters'],marks):
   assert abs(float(r['start_time'])-f/24.)<.0011
   assert r['tags']['title']==label
 atoms(p)
 print(p.name,'%d x %d   %.6f s   %.2f MB   %.3f Mbps'%(v['width'],v['height'],n/24.,p.stat().st_size/1e6,int(v['bit_rate'])/1e6))
 packet=ptscheck(p,n)
 ares=audioCheck(p,2000*(first-1),2000*n,master,fadein,fadeout)
 dig=hashlib.sha256()
 with p.open('rb') as fh:
  for chunk in iter(lambda:fh.read(1<<23),b''):dig.update(chunk)
 checksum=dig.hexdigest()
 data.update(audio=ares,video=packet,sha256=checksum)
 (ROOT/'logs'/(p.stem.replace('.tmp-','')+'-mux.json')).write_text(json.dumps(data,indent=2))
 return data
def mux(key,name=None,first=1,preview=False,chapter=True,master=MIX,bitrate=320,aacmode='twoloop',checkonly=False):
 path=EDIT/(key+'.mp4')
 name=name or key+'-final'
 output=EDIT/(name+'.mp4')
 vide=meta(path)['streams'][0];n=int(vide['nb_frames'])
 a=first-1
 vol=[]
 start_sample=a*2000;duration=n/24.
 afilt=[f'atrim=start_sample={start_sample}:end_sample={(a+n)*2000}','asetpts=PTS-STARTPTS']
 fadein=fadeout=0.
 if preview:
  fadeout=round(min(duration*.23,.545),4)
  if first>1:
   fadein=round(min(duration*.179,.18),4)
   afilt.append('afade=type=in:ss=0:ns=%s:curve=hsin'%round(fadein*SAMPLE))
  afilt.append('afade=type=out:ss=%s:ns=%s:curve=hsin'%(n*2000-round(fadeout*SAMPLE),round(fadeout*SAMPLE)))
  chapter=False
 if n<1440:chapter=False
 title='Sutro Baths'
 desc='An afternoon in San Francisco, circa 1900. An original 3D reconstruction.'
 if preview:title+=' | Excerpt'
 if vide['width']==1280:
  title+=' | Screening copy'
  desc+=' Early viewing copy in 720p.'
 if checkonly:
  check(output,first,n,fadein,fadeout,chapter,master);return
 stage=output.with_name('.tmp-'+output.name)
 args=['ffmpeg','-nostdin','-y','-hide_banner','-nostats','-i',str(path),'-i',str(master),'-map','0:v:0','-map','1:a:0','-map_chapters','1' if chapter else '-1','-c:v','copy','-c:a','aac','-aac_coder',aacmode,'-b:a',str(bitrate)+'k','-ar','48000','-ac','2','-af',','.join(afilt),'-metadata','title='+title,'-metadata','description='+desc,'-metadata','genre=Animation','-metadata:s:v:0','handler_name=Sutro Baths','-metadata:s:a:0','handler_name=Music and pool ambience','-metadata:s:a:0','language=zxx','-disposition:a:0','default','-movflags','+faststart+write_colr','-video_track_timescale','24000','-movie_timescale','24000',str(stage)]
 if chapter:sound_captions.attach(args,CAPTIONS)
 with open(ROOT/'logs'/(name+'-mux.log'),'w') as log:
  print(shlex.join(args),file=log,flush=True)
  sp.run(args,check=True,stderr=log)
 if chapter:sound_captions.finalize(stage,CAPTIONS)
 check(stage,first,n,fadein,fadeout,chapter,master)
 stage.replace(output)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('key')
 p.add_argument('name',nargs='?')
 p.add_argument('-s',type=int,default=1)
 p.add_argument('--bitrate',type=int,default=320)
 p.add_argument('--preview',action='store_true')
 p.add_argument('--plain',action='store_true')
 p.add_argument('--check',action='store_true')
 p.add_argument('--aac',type=str,default='twoloop')
 p.add_argument('--audio',type=Path,default=MIX)
 a=p.parse_args()
 mux(a.key,a.name,a.s,a.preview,not a.plain,a.audio,a.bitrate,a.aac,a.check)
