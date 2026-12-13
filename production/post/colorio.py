"""Match Blender's display transform while compositing in scene linear."""
from pathlib import Path
import numpy as np
import cv2,OpenEXR,PyOpenColorIO as ocio
import functools, time
ROOT=Path(__file__).resolve().parents[1]
configfile=ROOT/'bin/blender-4.5.4-linux-x64/4.5/datafiles/colormanagement/config.ocio'
@functools.lru_cache(None)
def processor(look='AgX - Medium High Contrast',view='AgX',display='sRGB'):
 config=ocio.Config.CreateFromFile(str(configfile))
 src='Linear Rec.709'
 group=ocio.GroupTransform()
 if look:
  g=ocio.LookTransform(src=src,dst=src,looks=look)
  group.appendTransform(g)
 g=ocio.DisplayViewTransform(src=src,display=display,view=view)
 group.appendTransform(g)
 return config.getProcessor(group).getDefaultCPUProcessor()
def colored(rgb,exp=.24,**kw):
 c=processor(**kw)
 im=np.ascontiguousarray(rgb,dtype='f')*(2.**exp)
 c.applyRGB(im)
 return im
def read(path):
 with OpenEXR.File(str(path)) as file:
  return np.float32(file.channels()['RGB'].pixels)
def write(path,im,q=98,high=False):
 out=Path(path);out.parent.mkdir(parents=True,exist_ok=True)
 if high:
  data=(np.clip(im[:,:,::-1],0.,1.)*65535.+.5).astype('uint16')
 else:data=(np.clip(im[:,:,::-1],0.,1.)*255.+.5).astype('uint8')
 params=[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444] if out.suffix=='.jpg' else [cv2.IMWRITE_PNG_COMPRESSION,3]
 assert cv2.imwrite(str(out),data,params)
if __name__=='__main__':
 import sys
 src=Path(sys.argv[1])
 head=OpenEXR.File(str(src),header_only=True).header()
 print({k:v for k,v in head.items() if k.startswith('cycles')})
 t=time.perf_counter()
 original=read(src);t1=time.perf_counter()
 im=colored(original)
 print('I/O',round(t1-t,2),'AgX',round(time.perf_counter()-t1,2))
 truth=cv2.imread(str(src.with_suffix('.jpg')))[:,:,::-1]/np.float32(255.)
 for n in (original,im,truth):
  print('Mean',np.round(n.mean(axis=(0,1)),4),np.percentile(n[::5],[.05,1,10,50,95,99.9,100]).round(4))
 for f in [1,8,32]:
  diff=(cv2.resize(truth,None,fx=1./f,fy=1./f,interpolation=cv2.INTER_AREA)-cv2.resize(np.clip(im,0.,1.),None,fx=1./f,fy=1./f,interpolation=cv2.INTER_AREA))*255.
  print('8bit delta',f,diff.min(),diff.max(),np.mean(abs(diff)),diff.mean((0,1)))
