"""Two lossless numerical fields for a shutter-centred native Blender point cloud."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import sys,hashlib,json
import numpy as np
import OpenEXR
base=Path(__file__).resolve().parent
def pack(src):
 nums=json.loads((src/'counts.json').read_text())
 assert [v[0] for v in nums]==list(range(433,505))
 maximum=max(i[1] for i in nums)
 width=2048;rows=(maximum+width-1)//width
 height=len(nums)*rows
 target=src/'packed';target.mkdir(parents=True,exist_ok=True)
 # A strip of rows per exposure. RGB stores XYZ and alpha carries
 # radius or phase. Unused slots are frozen, with a radius of zero.
 pix=np.zeros((2,height,width,4),dtype='<f4')
 pix[0,:,:,3]=.25
 pix[1,:,:,3]=.25
 labels=('Surface air • location and radius','Surface air • rate and phase')
 layout=dict(origin=[12.,43.,0.],width=width,height=height,rows=rows,maximum=maximum,start=433,end=504,files=[])
 for f,n,_,__ in nums:
  d=np.load(src/f'{f:04}.npy')
  assert d.shape==(n,10)
  tile=(f-layout['start'])*rows
  view=pix[:,tile:tile+rows].reshape(2,-1,4)
  assert np.shares_memory(view,pix)
  view[0,:n,:3]=d[:,:3]-np.array(layout['origin'])
  view[0,:n,3]=.25+128.*d[:,3]
  view[1,:n,:3]=d[:,4:7]
  view[1,:n,3]=.25+np.mod(d[:,7],np.pi*2)/np.float32(np.pi*2)
  assert np.allclose(view[0,:n,:3]+layout['origin'],d[:,:3],atol=1.2e-6,rtol=0)
  assert np.allclose((view[0,:n,3]-.25)/128.,d[:,3],atol=1.5e-9,rtol=0)
  assert np.isfinite(view).all()
 for i,tag in enumerate(labels):
  p=target/(tag+'.exr')
  img=np.ascontiguousarray(pix[i,::-1])
  with OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},dict(RGBA=img)) as h:h.write(str(p))
  with OpenEXR.File(str(p)) as h:assert np.array_equal(img,h.channels()['RGBA'].pixels)
  layout['files'].append(dict(file=p.name,size=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
 (target/'schedule.json').write_text(json.dumps(layout,indent=1,ensure_ascii=False))
 print(layout)
if __name__=='__main__':pack(base/sys.argv[1])
