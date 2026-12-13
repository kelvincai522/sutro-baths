from pathlib import Path
import sys,zipfile,os,time,shutil
import subprocess as sp
import json,struct,zlib,hashlib,tempfile
import numpy as np
import cv2
BASE=Path(__file__).resolve().parent
root=BASE.parent
assets=BASE/'Sutro-Baths-finishing.zip'
blender=root/'bin/blender'
def invoke(folder,*args):
 subprocess_env=dict(os.environ,OPENBLAS_NUM_THREADS='1',NUMBA_NUM_THREADS='9',PATH=str(blender.parent)+os.pathsep+os.environ['PATH'])
 return sp.run([sys.executable,*map(str,args)],check=True,cwd=folder,env=subprocess_env)
def picture(file,target):
 bgr=cv2.imread(str(file),cv2.IMREAD_UNCHANGED)
 assert bgr.shape==(2160,3840,3) and bgr.dtype==np.uint16
 png=file.read_bytes()
 assert png[37:41]==b'cICP'
 assert png[41:45]==(bytes([9,16,0,1]) if target=='H' else bytes([1,13,0,1]))
 q=bgr.transpose(2,0,1)[[1,0,2]].reshape(6480,3840)
 if not target:return q
 p=root/'digital'/target/'0526.gbr'
 m=np.memmap(p,mode='r',dtype='<u2',shape=q.shape)
 delta=cv2.absdiff(m,q)
 print(target,'8bit display code delta, mean',delta.mean()/257.,'maximum',delta.max()/257.,'pixels over one code',int((delta>257).sum()),flush=True)
 assert delta.mean()<.005*257 and delta.max()<1.*257
 return q
def run():
 assert hashlib.sha256(assets.read_bytes()).hexdigest()==(root/'logs/finishing.sha256').read_text().split()[0]
 with tempfile.TemporaryDirectory(dir=BASE) as tmp:
  local=Path(tmp)/'Sutro-Finishing'
  with zipfile.ZipFile(assets) as z:z.extractall(tmp)
  assert all(p.suffix not in ('.pyc','.so','.pyd','.exe') for p in local.rglob('*'))
  invoke(local,'develop.py','example','-o','Wet','--hdr')
  invoke(local,'develop.py','example','-o','Wet','--hdr')
  invoke(local,'develop.py','example','-o','Dry','--dry')
  wet=picture(local/'Wet'/'SDR'/'0526.png','G')
  hdr=picture(local/'Wet'/'PQ'/'0526.png','H')
  dry=picture(local/'Dry'/'SDR'/'0526.png','F')
  peak=cv2.absdiff(wet,dry)
  print('Effect vs dry glass RMS',np.float32(peak).std()/257.,'max',peak.max()/257.,flush=True)
  assert peak.max()>2570 and peak.mean()>2
  for fmt in ['sdr','hdr']:
   args=('assemble.py','Wet',fmt+'.mp4','--preset','fast')
   invoke(local,*args,*(['--hdr'] if fmt=='hdr' else []))
print('Check',assets.name,flush=True)
run()
print('Checked package',assets.stat().st_size)
