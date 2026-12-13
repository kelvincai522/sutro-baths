"""Pack 24 Hz simulation samples as Blender-native numerical textures.
One origin texel per simulation vertex, sampling *only* at texel centres.
In between frames the two bracketing samples are evaluated by Geometry Nodes.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,OpenEXR
from pathlib import Path
import json,hashlib,sys,time
root=Path(__file__).resolve().parent/'ground'/'reef'
a=root/'book';a.mkdir(exist_ok=True)
def load(k,f):
 i=min(f,290)
 if k=='surge':
  data=np.load(root/'sheet'/('sea%+04d.npy'%i))
  return data
 q=np.load(root/'spray'/('spindrift%+04d.npy'%i)).reshape((-1,512,4))
 q[:,:,3]+=.5
 return q
def pack(k,folio,first,nx,ny):
 t=time.perf_counter();ref=load(k,first)
 h,w,c=ref.shape
 mat=np.empty((h*ny,w*nx,c),ref.dtype)
 for j in range(nx*ny):
  q=load(k,first+j)
  assert q.dtype==ref.dtype and q.shape==ref.shape
  assert np.isfinite(q).all()
  y,x=divmod(j,nx)
  mat[(ny-y-1)*h:(ny-y)*h,x*w:(x+1)*w,:]=q[::-1]
 name=f'{k}-{folio:02d}'
 p=a/(name+'.exr')
 print(name,mat.shape,mat.dtype,'in',np.min(mat,axis=(0,1)),'to',np.max(mat,axis=(0,1)),flush=True)
 path=a/('new-'+name+'.exr')
 header={'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage,'framesFrom':first,'sequence':k}
 with OpenEXR.File(header,{'RGBA':mat}) as f:f.write(str(path))
 with OpenEXR.File(str(path)) as f:
  verify=f.channels()['RGBA'].pixels
  assert verify.shape==mat.shape and verify.dtype==mat.dtype and np.array_equal(verify,mat)
 path.replace(p)
 stat=dict(name=name,file=p.name,first=first,grid=[nx,ny],shape=[w,h],size=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
 print(name,round(stat['size']*1e-6,2),'MB','verified in',round(time.perf_counter()-t,2),'s',flush=True)
 return stat
def build(name,nx,ny,first=-2,count=2):
 item={}
 for k in ('surge','spray'):
  item[k]=[pack(k,i+1,first+i*nx*ny,nx,ny) for i in range(count)]
 (a/f'{name}.json').write_text(json.dumps(item,indent=1))
if __name__=='__main__':build(sys.argv[1],*map(int,sys.argv[2:]))
