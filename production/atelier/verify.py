"""Ensure the exported recipe makes the same 4K frames."""
import sys,cv2,numpy as np,json,hashlib
from pathlib import Path
folder=Path('atelier')/sys.argv[1]
def check(source,dest):
 bgr=cv2.imread(str(source),cv2.IMREAD_UNCHANGED)
 assert bgr.dtype==np.uint16 and bgr.shape==(2160,3840,3),bgr.shape
 pic=bgr.transpose(2,0,1)[[1,0,2]]
 reference=np.memmap(dest,dtype='<u2',mode='r',shape=pic.shape)
 maxchange=cv2.absdiff(pic.reshape(6480,3840),reference.reshape(6480,3840))
 print(str(source),hashlib.sha256(pic.tobytes()).hexdigest()[:8],'absolute error',round(maxchange.mean()*255./65535.,7),maxchange.max()/257.,'8 bits',flush=True)
 assert maxchange.mean()<1 and maxchange.max()<256
for meta in sorted((folder/'records').glob('*.json')):
 r=json.loads(meta.read_text())
 f=int(meta.stem)
 for k,key in [('SDR','G'),('PQ','H')]:
  src=folder/k/f'{f:04}.png'
  if k in r['sha256']:
   assert r['sha256'][k]==hashlib.sha256(src.read_bytes()).hexdigest()
   check(src,Path('digital')/key/f'{f:04}.gbr')
