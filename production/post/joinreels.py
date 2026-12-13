"""Hold a clean cut from the surf to the promenade. Keep every original video access unit.

The reels have the same AVC profile, shutter rate and stream time base. The VCL
hash test excludes only SPS, PPS and supplemental metadata from the comparison.
A single stereo encode avoids a second audio priming delay at the cut.
"""
from pathlib import Path
import subprocess as sp
import re,sys,os,hashlib,json,shutil
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,soundfile as sf
from transfer import ROOT,EDIT
import package,sound_captions
sys.path.insert(0,str(ROOT/'guide'))
import shore_web
from cues import marks
shore=ROOT/'sound'/'surf'/'prints'/'The western shore.wav'
hall=package.MIX
out=ROOT.parent/'outputs'
name='Sutro-Baths-Coast-and-Hall-4K.mp4'
def plus(m):
 h,u,s=map(int,m.groups())
 t=(h*60+u)*60+s+12
 return '%02d:%02d:%02d'%(t//3600,t//60%60,t%60)
def cues():
 s=(ROOT/'guide'/'hall.vtt').read_text()
 assert s.startswith('WEBVTT\n\n') and shore_web.VTT.startswith('WEBVTT\n\n')
 hallcc=re.sub(r'(\d\d):(\d\d):(\d\d)(?=\.)',plus,s[8:])
 cc=EDIT/'landfall.vtt'
 cc.write_text(shore_web.VTT.rstrip()+'\n\n'+hallcc.rstrip()+'\n')
 start=[(0,'The western shore')]+[(a+288,b) for a,b in marks]
 meta=EDIT/'landfall.ffmeta'
 t=';FFMETADATA1\n'
 for (i,label), (j,_) in zip(start,start[1:]+[(1728,'')]):
  t+='[CHAPTER]\nTIMEBASE=1/24\nSTART=%d\nEND=%d\ntitle=%s\n'%(i,j,label)
 meta.write_text(t)
 return start,meta,cc
def mix():
 src=[]
 for f,length in [(shore,12),(hall,60)]:
  z,sr=sf.read(f,dtype='float64')
  assert z.shape==(length*48000,2) and sr==48000 and np.isfinite(z).all()
  src.append(z)
 a,b=src
 # The original tracks have written fades. Check the zero crossing at the picture edit.
 assert max(np.max(abs(a[-1])),np.max(abs(b[0])))<.001
 path=EDIT/'landfall.wav'
 sf.write(path,np.concatenate(src),48000,subtype='PCM_24')
 return path

def vcl(p):
 a=sp.check_output(['ffmpeg','-v','error','-nostdin','-i',str(p),'-map','0:v:0','-c:v','copy','-bsf:v','filter_units=pass_types=1|5','-f','framehash','-hash','sha256','-']).decode()
 return [s.rsplit(',',1)[-1].strip() for s in a.splitlines() if s and s[0].isdigit()]
def stream(p,frames):
 data=package.movieinfo(p)
 v,=data['streams']
 assert (v['codec_type'],v['codec_name'],v['width'],v['height'],v['time_base'],v['r_frame_rate'])==('video','h264',3840,2160,'1/24000','24/1')
 assert int(v['nb_frames'])==frames
 assert v['pix_fmt']=='yuv420p' and v['color_space']=='bt709'
 assert abs(float(v['start_time']))<.00001
 return v
def full(key='Farallon',test=False):
 if test:
  plan=[(EDIT/'coast-StrandDay-P-244-279.mp4',36,8),(EDIT/'hall-excerpt.mp4',72,20)]
 else:
  plan=[(EDIT/f'coast-{key}-P-1-288.mp4',288,1),(EDIT/'minute.mp4',1440,1)]
 raw=EDIT/'landfall.ffconcat'
 row=['ffconcat version 1.0'];hs=[]
 for f,count,reps in plan:
  s=stream(f,count);print(f.name,'frame count',count,flush=True)
  hashes=vcl(f)
  assert len(hashes)==count and len(set(hashes))==count
  hs.extend(hashes*reps)
  row.extend([f"file '{f.name}'\nduration {count/24:.6f}"]*reps)
 assert len(hs)==1728
 if not test:assert len(set(hs))==1728
 raw.write_text('\n'.join(row)+'\n')
 chapters,meta,cc=cues()
 audio=mix()
 tmp=EDIT/('.trial-joined.mp4' if test else '.tmp-'+name)
 args=['ffmpeg','-y','-nostdin','-v','error','-xerror','-f','concat','-safe','0','-i',str(raw),'-i',str(audio),'-i',str(meta),'-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac','-aac_coder','twoloop','-b:a','320k','-ar','48000','-ac','2','-metadata','genre=Animation','-metadata','title=Sutro Baths | From the Pacific to the plunge','-metadata','description=A reconstruction of San Francisco around 1900. Twelve seconds on the Pacific shore followed by a minute in the baths.','-metadata:s:a:0','language=zxx','-metadata:s:a:0','handler_name=Surf, music and pool ambience','-metadata:s:v:0','handler_name=Sutro Baths','-movflags','+faststart+write_colr','-video_track_timescale','24000','-movie_timescale','24000',str(tmp)]
 sound_captions.attach(args,cc,3)
 sp.run(args,check=True)
 sound_captions.finalize(tmp,cc)
 package.check(tmp,1,1728,0.,0.,False,audio)
 rec=package.movieinfo(tmp)
 got=rec['chapters'];assert len(got)==len(chapters)
 for (a,label),(b,_),v in zip(chapters,chapters[1:]+[(1728,'')],got):
  assert v['tags']['title']==label
  assert abs(float(v['start_time'])-a/24.)<.0011 and abs(float(v['end_time'])-b/24.)<.0011
 assert hs==vcl(tmp)
 print('All 1728 coded pictures match. All chapter boundaries and labels match.',flush=True)
 # Verify the transition after decoding, including IDR and B-frames.
 sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','5','-ss','11','-i',str(tmp),'-map','0:v:0','-an','-t','2','-f','null','-'],check=True)
 if test:return
 sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','6','-i',str(tmp),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
 published=out/name
 tmp.replace(EDIT/name)
 stage=out/('.install-'+name)
 shutil.copyfile(EDIT/name,stage)
 assert hashlib.sha256((EDIT/name).read_bytes()).digest()==hashlib.sha256(stage.read_bytes()).digest()
 stage.replace(published)
 print('Delivered',published.name,published.stat().st_size)
if __name__=='__main__':
 tag=sys.argv[1] if len(sys.argv)>1 else 'Farallon'
 full(tag,tag=='test')
