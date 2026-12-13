"""Pairs of time-locked views at the breakwater and tramway.

The first coastal print has 1536 pixels across. Sample the same
rectangular field of view in the 3840-pixel exposure and reduce it
before comparison. Neither camera is repositioned or reprojected.
"""
import os,sys,json,base64,hashlib
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,cv2
D=Path(__file__).resolve().parent
ROOT=D.parent
P=ROOT/'previews'/'shore'/'Slate'
Q=ROOT/'digital'/'FarallonP'
cache=D/'retakes'
# Coordinates in the early survey camera, in pixels. Both crops have
# even origins so they fall on exact pixel boundaries in both sizes.
survey=[
 ('breakwater','Flag Rock',88,111,101,716,244,
  'The breakers come up against the south wall. Follow the timber along the crest and the spray beside the rails. The earlier coastal tests were rendered at 1536 × 864. Both views use the same scale here.'),
 ('tram','Tramway',250,273,261,436,144,
  'Look for the worker by the cart, then the reflection in the west windows. The surf runs into the smaller stones at the foot of the wall. Here too, the new 4K image is reduced to the scale of the earlier test.')]
def basetake(src,frame):
 import OpenEXR
 sys.path.insert(0,str(ROOT/'post'))
 from northlight import exterior
 with OpenEXR.File(str(src)) as raw:
  h=raw.header()
  assert int(h['Frame'])==frame and Path(h['File']).name=='GALE.blend'
  assert h['Camera'].startswith('North from Cliff House')
  assert int(h['cycles.ViewLayer.samples'])==47 and np.all(h['dataWindow'][1]+1==[1536,864])
  rgb=raw.channels()['RGB'].pixels.astype('f')
 res=exterior(rgb,frame,'P')
 return np.uint8(np.clip(res[:,:,::-1]*255+.5,0,255))
def current(src,f,x,y):
 data=src.read_bytes()
 meta=json.loads(src.with_suffix('.json').read_text())
 assert meta['frame']==f and meta['grade']=='P' and meta['dimensions']==[3840,2160]
 assert hashlib.sha256(data).hexdigest()==meta['crc']
 z=np.frombuffer(data,dtype='<u2').reshape(3,2160,3840)
 a,b=x*5//2,y*5//2
 img=np.uint8(z[[1,0,2],b:b+1200,a:a+1920].transpose(1,2,0).astype('f')/257.+.5)
 return cv2.resize(img,(768,480),interpolation=cv2.INTER_AREA)
def uri(p):return 'data:image/webp;base64,'+base64.b64encode(p.read_bytes()).decode()
def record(case,f,which,commit):
 tag,_,_,_,_,x,y,_=case
 assert x%2==y%2==0 and 0<=x<=768 and 0<=y<=384
 folder=cache/tag/('Slate' if not which else Q.name)
 source=(P/f'{f:04}.exr',Q/f'{f:04}.gbr')[which]
 if not source.exists() or (which and not source.with_suffix('.json').is_file()):return
 key=(source.stat().st_mtime_ns,source.stat().st_size,f,x,y,90)
 dst=folder/(f'{f:04}-'+hashlib.sha256(str(key).encode()).hexdigest()[:12]+'.webp')
 if not dst.exists() and commit:
  folder.mkdir(exist_ok=True,parents=True)
  img=current(source,f,x,y) if which else basetake(source,f)[y:y+480,x:x+768]
  assert img.shape==(480,768,3)
  ok,m=cv2.imencode('.webp',img,[cv2.IMWRITE_WEBP_QUALITY,90])
  assert ok and np.std(img.astype('f')-cv2.imdecode(m,cv2.IMREAD_COLOR))<7.5
  dst.write_bytes(m.tobytes())
 if dst.is_file():return dst
def compare(a,b):
 # The corner displacements should cluster at zero outside the revised areas.
 def read(p):return cv2.imread(str(p),0)
 left,right=read(a),read(b)
 corners=cv2.goodFeaturesToTrack(left,225,.027,10,blockSize=5)
 to,valid,err=cv2.calcOpticalFlowPyrLK(left,right,corners,None,winSize=(21,21),maxLevel=2)
 good=valid.ravel()==1
 distance=np.linalg.norm((to-corners).reshape(-1,2),axis=1)
 return [int(good.sum()),round(float(np.median(distance[good])),4),round(float(np.mean(distance[good]<2.)),5)]
def material(commit=False,final=False,working=False):
 result=[]
 live=(ROOT.parent/'outputs'/'Sutro-Baths-Western-Shore-4K.mp4').exists()
 for case in survey:
  tag,name,lo,hi,home,x,y,note=case
  pairs=[];measures=[]
  for f in range(lo,hi+1):
   old=record(case,f,0,commit)
   now=record(case,f,1,commit)
   if not old or not now:continue
   if commit:measures.append(compare(old,now))
   a,b=uri(old),uri(now)
   assert a!=b
   pairs.append([a,b])
  if len(pairs)<hi-lo+1:
   if final:raise RuntimeError('Missing paired frames of '+tag)
   continue
  if commit:
   log=cache/tag/'registration.json'
   log.write_text(json.dumps(measures))
   print('Median matched corner difference in pixels and fraction registering within 2 pixels',np.median(measures,axis=0),flush=True)
  if live or working:
   result.append(dict(tag=tag,name=name,first=lo,home=home,note=note,pairs=pairs,shore=True))
 if final:assert len(result)==2 and live
 return result
if __name__=='__main__':
 cv2.setNumThreads(1)
 print('Ready',len(material(True,False,True)))
