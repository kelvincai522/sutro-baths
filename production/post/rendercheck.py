"""Make an independent viewing print from selected camera rolls, with temporary color treatment."""
from wetplate import *
import subprocess as sp
import sys,os
def ready(key,src,a,b,look,wide=1920):
 # No playback text, thumbnails or source data are included.
 home=ROOT/'screenings'/key
 home.mkdir(exist_ok=True,parents=True)
 path=home/'A.mp4'
 length=b-a+1
 q=sp.Popen(['ffmpeg','-nostdin','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb48le','-s',str(wide)+'x'+str(wide*9//16),'-r','24','-i','-','-an','-vf','zscale=rangein=full:matrixin=gbr:range=limited:matrix=bt709:primaries=bt709:transfer=bt709:primariesin=bt709:transferin=bt709:dither=error_diffusion,format=yuv420p','-c:v','libx264','-threads','6','-crf','14','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','faststart',str(path)],stdin=sp.PIPE)
 for i,f in enumerate(range(a,b+1)):
  x=read(ROOT/'frames'/src/f'{f:04d}.exr')
  if wide<3840:x=resize(x,wide)
  y=exposure(x,f,look)
  if i%8==0:
   print(f,key,look,flush=True)
   write(home/f'{i//8+1}.jpg',y,97)
  q.stdin.write((y*65535.+.5).astype('<u2').tobytes())
 q.stdin.close()
 assert q.wait()==0
 count=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(path)])
 assert int(count)==length
 print(key,'exposures',length,flush=True)
if __name__=='__main__':
 key,src,x,j,v=sys.argv[1:6]
 ready(key,src,int(x),int(j),v)
