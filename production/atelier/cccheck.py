"""Check the archive tools on a downscaled test run of the complete timeline."""
from pathlib import Path
import subprocess as sp, numpy as np, json, cv2, hashlib, sys
from tempfile import TemporaryDirectory
base=Path(__file__).resolve().parent
kit=base/'Sutro-Finishing'
cv2.setNumThreads(1)
with TemporaryDirectory(dir=base) as target:
 t=Path(target)
 for name in ['records','SDR']:(t/name).mkdir()
 ff=['ffmpeg','-nostdin','-v','error','-threads','3','-i','edit/Check-CC-Screening.mp4','-an','-sn','-filter_threads','2','-vf','scale=320:180:flags=lanczos','-pix_fmt','bgr48le','-f','rawvideo','-']
 with sp.Popen(ff,stdout=sp.PIPE) as video:
  for f in range(1,1441):
   data=video.stdout.read(320*180*6)
   rgb=np.frombuffer(data,dtype='<u2').reshape(180,320,3)
   ok,b=cv2.imencode('.png',rgb,[cv2.IMWRITE_PNG_COMPRESSION,0]);assert ok
   (t/'SDR'/('%04d.png'%f)).write_bytes(b.tobytes())
   (t/'records'/('%04d.json'%f)).write_text(json.dumps(dict(size=[320,180],recipe=dict(frame=f),sha256=dict(SDR=hashlib.sha256(b).hexdigest()))))
  assert video.stdout.read()==b'' and not video.wait()
 output=t/'whole.mp4'
 sp.run([sys.executable,str(kit/'assemble.py'),str(t),str(output),'--preset','fast'],check=True)
 verify=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-show_streams','-of','json',str(output)]))
 assert len(verify['chapters'])==11
 text=next(q for q in verify['streams'] if q['codec_type']=='subtitle')
 assert not text['disposition']['default'] and int(text['nb_frames'])==36
 print('Complete minute kit CC render OK')
