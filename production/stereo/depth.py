"""Read true depth in the 3D hall; choose a parallel stereo span for each camera setup."""
from catalog import *
import numpy as np, OpenEXR,cv2
from PIL import Image,ImageDraw
cv2.setNumThreads(1)
folder=root/'frames'/'OcularProof'
def score(f,zplane,span):
 p=folder/('%04d-04.exr'%f)
 rec=json.loads(p.with_suffix('.json').read_text())
 ratio=rec['lens']/rec['sensor']
 with OpenEXR.File(str(p)) as file:
  keys=file.channels()
  name=next(k for k in keys if k.endswith('Depth.Z') or '.Depth' in k)
  z=np.float32(keys[name].pixels)
 h,w=z.shape
 y,x=np.mgrid[:h,:w].astype(np.float32)
 x=(x+.5-w*.5)/w/ratio;y=(y+.5-h*.5)/w/ratio
 # Cycles' depth pass is distance along the ray.
 depth=z/np.sqrt(1.+x*x+y*y)
 def percentile(d,p=[0,.1,1,4,10,25,50,90,99,100]):
  return np.round(np.percentile(d,p),3)
 dep=np.minimum(depth,999.)
 di=100.*span*ratio*(1./depth-1./zplane)
 print(f,'z',percentile(dep)[:9],'D%',percentile(di,[0,2,50,75,97,99,99.9,100]),'over %.3f%%'%np.mean(100.*(np.abs(di)>1.67)),flush=True)
 ref=cv2.applyColorMap(np.uint8(np.clip((di+2.)/4.,0.,1.)*255+.5),cv2.COLORMAP_INFERNO)[:,:,::-1]
 raw=Image.fromarray(ref)
 d=ImageDraw.Draw(raw)
 d.text((12,8),str(f)+'   '+str(np.round(span*1000))+'mm    -2% to 2%',stroke_width=2,stroke_fill='black')
 return raw
if __name__=='__main__':
 thumb=Image.new('RGB',(1152,4*324))
 for j,row in enumerate(json.loads((HERE/'plates.json').read_text())):
  out=score(*row)
  thumb.paste(out,((j%2)*576,(j//2)*324))
 thumb.save(HERE/'range.jpg',quality=94)
