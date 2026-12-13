from exposures import master
"""Encode and verify 4K, 10-bit, PQ HEVC. Chroma sampling after output transform."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from package import *
import argparse,subprocess,math,hashlib,time,json
from statistics import mean
from pathlib import Path
from fractions import Fraction
FORMAT='zscale=w=3840:h=2160:filter=spline36:rangein=full:matrixin=gbr:transferin=smpte2084:primariesin=bt2020:range=limited:matrix=bt2020nc:transfer=smpte2084:primaries=bt2020:chromal=left:dither=error_diffusion,format=yuv420p10le,setsar=1/1'
VOL='G(13250,34500)B(7500,3000)R(34000,16000)WP(15635,16450)L(10000000,5)'
def maxes(seg):
 ms=[]
 for f in seg.fs:
  md,_=verify(f,seg.frame(f),check=False)
  assert md['eotf']=='PQ' and md['master']=='1000 nit P3-D65'
  assert md['frame']==f and md['grade']=='Prism' and master(f,md['src'],md['samples'])
  assert json.loads((ROOT/'digital'/'G'/('%04d.json'%f)).read_text())['crc']==md['before_hash']
  ms.append(md)
 peak=max(x['cll'] for x in ms);ave=max(x['fall'] for x in ms)
 print('Maximum RGB component, per frame average maxRGB, peak Y, mean Y:',round(peak,2),round(ave,2),round(max(x['ymax'] for x in ms),2),round(mean(x['yav'] for x in ms),2),flush=True)
 return math.ceil(peak),math.ceil(ave)
def specify(cll,preset='slow',crf=14.8,rate=98,workers=9,extra=''):
 assert len(cll)==2 and 0<cll[1]<=cll[0]<=1001
 vbv=rate*1000
 arg=f'log-level=info:pools={workers}:frame-threads=3:wpp=1:keyint=72:min-keyint=72:scenecut=0:open-gop=0:colorprim=bt2020:transfer=smpte2084:colormatrix=bt2020nc:range=limited:chromaloc=0:hdr10=1:hdr10-opt=1:master-display={VOL}:max-cll={cll[0]},{cll[1]}:aq-mode=3:aq-strength=0.84:psy-rd=1.85:psy-rdoq=1.18:deblock=-1,-1:bframes=4:ref=4:sao=1:selective-sao=2:level-idc=5.1:high-tier=1:vbv-maxrate={vbv}:vbv-bufsize={vbv}:vbv-init=0.9'
 if extra:arg+=':'+extra
 return ['-an','-vf',FORMAT,'-c:v','libx265','-pix_fmt','yuv420p10le','-profile:v','main10','-preset',preset,'-crf',str(crf),'-threads',str(workers),'-colorspace','bt2020nc','-color_primaries','bt2020','-color_trc','smpte2084','-color_range','tv','-chroma_sample_location','left','-x265-params',arg,'-tag:v','hvc1','-movflags','+faststart+write_colr','-video_track_timescale','24000','-movie_timescale','24000']
def inspect(file,seg,cll,show=True):
 data=movieinfo(file)
 v=next(q for q in data['streams'] if q['codec_type']=='video')
 assert v['width']==3840 and v['height']==2160 and v['r_frame_rate']==v['avg_frame_rate']=='24/1'
 assert v['codec_name']=='hevc' and v['profile']=='Main 10' and v['pix_fmt']=='yuv420p10le'
 assert v['color_range']=='tv' and v['color_space']=='bt2020nc' and v['color_primaries']=='bt2020' and v['color_transfer']=='smpte2084'
 assert v['chroma_location']=='left' and v['codec_tag_string']=='hvc1'
 assert v['time_base']=='1/24000' and int(v['nb_frames'])==seg.length
 assert float(v['start_time'])==0. and abs(float(v['duration'])-seg.duration)<.0001
 if show:print('PQ Main 10 level',v['level'],v['width'],v['height'],'frames',v['nb_frames'],'%.2f Mbps'%(float(v['bit_rate'])/1e6),flush=True)
 frames=json.loads(sp.check_output(PROBE+['-threads','2','-read_intervals','%+#6','-select_streams','v:0','-show_frames','-of','json',str(file)]))['frames']
 assert frames and frames[0]['key_frame']==1
 seq=frames[0].get('side_data_list',[])+v.get('side_data_list',[])
 keys={m['side_data_type']:m for m in seq}
 if show:print('SEI',list(keys),flush=True)
 cd=keys['Content light level metadata']
 assert (int(cd['max_content']),int(cd['max_average']))==cll,(cd,cll)
 m=keys['Mastering display metadata']
 ref=dict(green_x=.265,green_y=.69,blue_x=.15,blue_y=.06,red_x=.68,red_y=.32,white_point_x=.3127,white_point_y=.329,min_luminance=.0005,max_luminance=1000.)
 assert all(abs(float(Fraction(m[k]))-v)<.000003 for k,v in ref.items()),m
 data.update(mastering_volume=m,light_levels=cd)
 return data
def encode(seg,stem,preset='slow',crf=14.8,rate=98,workers=9,extra=''):
 seg.precheck()
 cll=maxes(seg)
 target=EDIT/(stem+'.mp4')
 stage=target.with_name('.tmp-'+target.name)
 log=ROOT/'logs'/(stem+'-hdr10.log')
 args=seg.raw()+specify(cll,preset,crf,rate,workers,extra)+[str(stage)]
 seg.ffmpeg(args,log)
 print(log.read_text()[-520:])
 inspect(stage,seg,cll)
 stage.replace(target)
 return target
def sound(seg,key,outname,audio=MIX,excerpt=False):
 src=EDIT/(key+'.mp4');dst=EDIT/(outname+'.mp4')
 stage=dst.with_name('.tmp-'+dst.name)
 cll=maxes(seg)
 inspect(src,seg,cll,False)
 title='Sutro Baths | 4K HDR'
 desc='An afternoon in San Francisco, circa 1900. A 3D reconstruction in HDR10.'
 start=(seg.start-1)*2000;n=seg.length*2000
 full=seg.length==1440 and seg.start==1
 track='1' if full else '-1'
 afilt=f'atrim=start_sample={start}:end_sample={start+n},asetpts=PTS-STARTPTS'
 fadein=fadeout=0.
 if excerpt:
  assert not full
  title+=' | Excerpt'
  fadeout=round(min(seg.duration*.23,.545),4)
  if seg.start>1:
   fadein=round(min(seg.duration*.179,.18),4)
   afilt+=',afade=type=in:ss=0:ns=%s:curve=hsin'%round(fadein*SAMPLE)
  afilt+=',afade=type=out:ss=%s:ns=%s:curve=hsin'%(n-round(fadeout*SAMPLE),round(fadeout*SAMPLE))
 cmd=['ffmpeg','-nostdin','-y','-hide_banner','-nostats','-i',str(src),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-map_chapters',track,'-c:v','copy','-bsf:v','filter_units=remove_types=32|33|34','-tag:v','hvc1','-c:a','aac','-aac_coder','twoloop','-b:a','320k','-ar','48000','-ac','2','-af',afilt,'-metadata','title='+title,'-metadata','description='+desc,'-metadata','genre=Animation','-metadata:s:v:0','handler_name=Sutro Baths HDR10','-metadata:s:a:0','handler_name=Music and pool ambience','-metadata:s:a:0','language=zxx','-disposition:a:0','default','-movflags','+faststart+write_colr','-video_track_timescale','24000','-movie_timescale','24000',str(stage)]
 if full:sound_captions.attach(cmd,CAPTIONS)
 with open(ROOT/'logs'/(outname+'-mux.log'),'w') as log:
  print(shlex.join(cmd),file=log,flush=True)
  sp.run(cmd,stderr=log,check=True)
 if full:sound_captions.finalize(stage,CAPTIONS)
 data=inspect(stage,seg,cll)
 a=next(s for s in data['streams'] if s['codec_type']=='audio')
 assert a['codec_name']=='aac' and int(a['sample_rate'])==SAMPLE and a['channels']==2
 assert int(a['duration_ts'])==n and float(a['start_time'])==0.
 assert float(data['format']['start_time'])==0. and abs(float(data['format']['duration'])-seg.duration)<.0011
 if full:
  assert len(data['chapters'])==len(marks)
  for r,(f,label) in zip(data['chapters'],marks):
   assert abs(float(r['start_time'])-f/24.)<.0011 and r['tags']['title']==label
 atoms(stage)
 packet=ptscheck(stage,seg.length)
 ares=audioCheck(stage,start,n,audio,fadein,fadeout)
 dig=hashlib.sha256()
 with stage.open('rb') as stream:
  for chunk in iter(lambda:stream.read(1<<22),b''):dig.update(chunk)
 data.update(audio=ares,video=packet,sha256=dig.hexdigest())
 (ROOT/'logs'/(outname+'-mux.json')).write_text(json.dumps(data,indent=1)+'\n')
 stage.replace(dst)
 print('Checked',dst.name,round(dst.stat().st_size/1e6,2),'MB',flush=True)
 return dst
def assess(seg,key):
 p=EDIT/(key+'.mp4')
 filt='[1:v]'+FORMAT+'[ref];[0:v][ref]psnr=stats_file=logs/'+key+'-pq-psnr.txt:stats_version=2'
 args=['-threads','6','-i',str(p)]+seg.raw()+['-filter_complex',filt,'-an','-f','null','-']
 log=ROOT/'logs'/(key+'-pq-compare.log')
 seg.ffmpeg(args,log)
 print(next(row for row in log.read_text().splitlines() if '] PSNR y:' in row),flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('key')
 ap.add_argument('-o','--out',default='')
 ap.add_argument('-s','--first',type=int,default=1)
 ap.add_argument('-e','--last',type=int,default=1440)
 ap.add_argument('--preset',default='slow')
 ap.add_argument('--crf',type=float,default=14.8)
 ap.add_argument('--rate',type=int,default=98)
 ap.add_argument('--workers',type=int,default=9)
 ap.add_argument('--extra',default='')
 ap.add_argument('--test',action='store_true')
 ap.add_argument('--resume',action='store_true')
 ap.add_argument('--excerpt',action='store_true')
 q=ap.parse_args()
 seg=Segment(q.first,q.last,'H')
 if not q.resume:encode(seg,q.key,q.preset,q.crf,q.rate,q.workers,q.extra)
 if q.out:sound(seg,q.key,q.out,excerpt=q.excerpt)
 if q.test:assess(seg,q.out or q.key)
