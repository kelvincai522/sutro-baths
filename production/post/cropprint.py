"""Apply the full-camera proofing transform to an EXR render region."""
from wetplate import *
from pathlib import Path
import json,sys
def make(test,stem,margin=4):
 d=ROOT/'frames'/'screen-tests'/test
 conf=json.loads((d/(stem+'.json')).read_text())
 name=conf['frame']
 f=f'{name:04d}'
 path=next((ROOT/'frames'/roll/(f+'.exr') for roll in ['Amber','UHD','Reverie','Bright','Sunrise'] if (ROOT/'frames'/roll/(f+'.exr')).exists()),None)
 m=read(path) if path else np.full((2160,3840,3),.16,'f')
 a=read(d/(stem+'.exr'))
 h,w=a.shape[:2]
 x=conf['x1'];y=conf['y2']-h
 if m.shape!=(2160,3840,3):m=cv2.resize(m,(3840,2160),interpolation=cv2.INTER_CUBIC)
 m[y:y+h,x:x+w]=a
 t=exposure(m,name,'T')
 folder=ROOT/'previews'/'proofs'/test
 folder.mkdir(exist_ok=True,parents=True)
 dest=folder/(stem+'.jpg')
 write(dest,t[y+margin:y+h-margin,x+margin:x+w-margin],99)
 print(dest,h,w,flush=True)
if __name__=='__main__':
 for stem in sys.argv[2:]:
  make(sys.argv[1],stem)
