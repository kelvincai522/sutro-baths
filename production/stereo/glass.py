"""Grade each distinct Cycles exposure, verify the optical record and retain nine views."""
import os,hashlib,time,sys,json
from catalog import HERE,root
from PIL import Image
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path.insert(0,str(root/'post'))
from sealook import read,process,np,cv2,OpenEXR
def make(f,convergence,base,i,src,dest,redo):
 ex=src/f'{f:04}-{i:02}.exr'
 if not ex.exists() or not ex.with_suffix('.json').exists():return False
 rec=json.loads(ex.with_suffix('.json').read_text())
 assert rec['frame']==f and rec['n']==i-4 and rec['samples']>=98
 assert abs(rec['span']-base)<1.e-6 and abs(rec['convergence']-convergence)<1.e-6
 rad=np.linalg.norm(np.subtract(rec['position'],rec['base']))
 assert abs(rad-abs((i-4)*base/2))<1.e-5,rad
 assert abs(rec['shift_x']+(i-4)*.5*rec['lens']/rec['sensor']*base/convergence)<1.e-6
 path=dest/f'F{f}-{i}.webp'
 if not redo and path.is_file() and path.stat().st_mtime>ex.stat().st_mtime:return True
 with OpenEXR.File(str(ex)) as im:
  h=im.header()
  assert int(h['Frame'])==f
  assert int(h['cycles.ViewLayer.samples'])==rec['samples']
  a=np.float32(im.channels()['RGB'].pixels)
 assert a.shape==(1080,1920,3) and np.isfinite(a).all()
 q=process(a,f,'F')
 assert np.isfinite(q).all()
 u=np.uint8((255.*q).clip(0.,255.)+.5)
 orig=Image.fromarray(u)
 tmp=path.with_name('.tmp-'+path.name)
 orig.save(tmp,quality=89,method=5)
 test=Image.open(tmp)
 v=np.asarray(test)
 diff=cv2.cvtColor(np.float32(u)-np.float32(v),cv2.COLOR_RGB2GRAY)
 psnr=20*np.log10(255./np.std(diff))
 assert psnr>33.,psnr
 tmp.replace(path)
 if i==4:
  th=orig.resize((282,159),Image.Resampling.LANCZOS)
  th.save(dest/f'F{f}-thumb.webp',quality=87,method=5)
 print('Camera',f,i,'written',path.stat().st_size,'Y PSNR',round(psnr,2),flush=True)
 return True
def press():
 src=root/'frames'/'Ocular'
 qpath=HERE/'imgs'
 plates=json.loads((HERE/'plates.json').read_text())
 out=[]
 for f,c,b in plates:
  got=[i for i in range(9) if make(f,c,b,i,src,qpath,'redo' in sys.argv)]
  if len(got)<9 and 'proof' not in sys.argv:raise ValueError(f'Only {got} of {f} available')
  if len(got)==9:
   hashes=[hashlib.sha256((qpath/f'F{f}-{i}.webp').read_bytes()).hexdigest() for i in range(9)]
   assert len(set(hashes))==9
   out.append([f,hashes])
 if len(out)==8:(HERE/'hashes.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':press()
