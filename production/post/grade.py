from exposures import master
"""Process a block of finished renders at native 4K, no frame blending. Keep the display master in gbrp16le."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from sealook import *
import json,argparse,hashlib
from datetime import datetime,timezone
from dataclasses import dataclass
@dataclass
class Grade:
 src:str='UHD'
 tag:str='F'
 look:str='T'
 redo:bool=False
 def setup(self):
  self.s=ROOT/'frames'/self.src
  self.dst=ROOT/'digital'/self.tag
  self.v=ROOT/'previews'/('view'+self.tag)
  self.dst.mkdir(exist_ok=True,parents=True)
  self.v.mkdir(exist_ok=True,parents=True)
  self.order=0
 def process(self,f):
  code='%04d'%f
  ex=self.s/(code+'.exr')
  y=self.dst/(code+'.gbr')
  p=self.v/(code+'.jpg')
  q=self.dst/(code+'.json')
  if not self.redo and y.exists() and p.exists() and q.exists() and y.stat().st_size==3840*2160*6:return -1
  if not ex.exists():return 0
  now=time.monotonic()
  # Verify PIZ data, frame sequence, sample cap and colour.
  with OpenEXR.File(str(ex)) as file:
   h=file.header()
   assert int(h.get('Frame','-1'))==f
   rgb=np.float32(file.channels()['RGB'].pixels)
   samples=int(h['cycles.ViewLayer.samples'])
   tcode=h.get('Time')
   rdur=h.get('cycles.ViewLayer.render_time')
  assert rgb.shape==(2160,3840,3)
  assert np.isfinite(rgb).all()
  if self.tag in ('F','water'):assert master(f,self.src,samples)
  lg=luma(rgb);peak=lg.max()
  minutes=lambda:round(time.monotonic()-now,2)
  flags=dict(frame=f,src=self.src,src_bytes=ex.stat().st_size,time=tcode,samples=samples,render=rdur,peak=round(float(peak),5),low=round(float(lg.min()),5),av=round(float(lg.mean()),5),read_s=minutes())
  del lg
  if 'water' in self.tag and 519<=f<=572:
   import filmwater
   rgb=filmwater.glass(rgb,f)
  res=process(rgb,f,self.look)
  del rgb
  assert np.isfinite(res).all()
  flags.update(grade=self.look,graded_s=minutes(),pix_min=float(res.min()),pix_max=float(res.max()))
  lab=luma(res)
  flags.update(y=round(float(lab.mean()),6),y_sd=round(float(lab.std()),6),qs=[round(float(t),5) for t in np.percentile(lab[::5,::5],[.1,1,5,50,95,99,99.9])],edge=round(float(cv2.Laplacian(lab,cv2.CV_32F).std()),6),broad=round(float(cv2.Laplacian(resize(lab,768),cv2.CV_32F).std()),6),low_Y=int((lab<.002).sum()),high_Y=int((lab>.998).sum()))
  del lab
  bgr=resize(res,1280)
  t=p.with_name('.tmp-'+p.name)
  write(t,bgr,96)
  t.replace(p)
  flags.update(RGB=[round(float(bgr[:,:,c].mean()),6) for c in range(3)])
  z=y.with_name('.tmp-'+y.name)
  result=np.empty((3,res.shape[0],res.shape[1]),dtype='<u2')
  np.clip(res,0,1,out=res);res*=65535.;res+=.5
  for j,c in enumerate((1,2,0)):result[j]=res[:,:,c]
  del res
  with open(z,'wb') as handle:handle.write(result.data)
  assert z.stat().st_size==3840*2160*6
  flags.update(crc=hashlib.sha256(result.data).hexdigest(),graded_utc=datetime.now(tz=timezone.utc).isoformat(timespec='seconds'),total_s=minutes())
  del result
  z.replace(y)
  z=q.with_name('.tmp-'+q.name)
  z.write_text(json.dumps(flags,ensure_ascii=False,indent=2)+'\n')
  z.replace(q)
  print(self.tag,code,flags['graded_utc'],flags['total_s'],'s','Y',flags['y'],'peak',round(flags['peak'],2),'SD',flags['y_sd'],'range',flags['qs'][0::3],flush=True)
  self.order+=1
  return 1
def read16(frame,version='F'):
 a=np.fromfile(ROOT/'digital'/version/('%04d.gbr'%frame),dtype='<u2').reshape((3,2160,3840))
 rgb=cv2.merge([a[2],a[0],a[1]])
 return np.float32(rgb)/65535.
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('start',nargs='?',type=int,default=1);p.add_argument('end',nargs='?',type=int,default=1440)
 p.add_argument('--files',type=str,default='')
 p.add_argument('--src',default='UHD');p.add_argument('--tag',default='F')
 p.add_argument('--look',default='T')
 p.add_argument('--overwrite',action='store_true')
 a=p.parse_args()
 fin=Grade(a.src,a.tag,a.look,a.overwrite)
 fin.setup()
 start=time.monotonic()
 fs=range(a.start,a.end+1) if not a.files else list(map(int,a.files.split(',')))
 for f in fs:
  if (ROOT/'logs'/('grade'+a.tag+'.stop')).exists():break
  if fin.process(f)==0 and a.src=='UHD':break
 print('Finished %d fresh frames in %.2fs'%(fin.order,time.monotonic()-start),flush=True)
