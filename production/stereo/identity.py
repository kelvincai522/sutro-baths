"""Verify the lens movement in screen space with optical tracks on the actual published views."""
import numpy as np, cv2,os,sys
from pathlib import Path
from catalog import *
from PIL import Image,ImageDraw
cv2.setNumThreads(2)
imdir=HERE/'imgs'
raw=root/'frames'/'Ocular'
pack=HERE/'check'
pack.mkdir(exist_ok=True)
def points(im):
 return cv2.goodFeaturesToTrack(im,4200,.008,5,blockSize=5)
def projs(a,b,pts,shift=1):
 opts=dict(winSize=(19,19),maxLevel=4,criteria=(cv2.TERM_CRITERIA_COUNT|cv2.TERM_CRITERIA_EPS,30,.02))
 u,status,c=cv2.calcOpticalFlowPyrLK(a,b,pts,None,**opts)
 v,back,e=cv2.calcOpticalFlowPyrLK(b,a,u,None,**opts)
 move=(u-pts)[:,0]
 error=np.linalg.norm(v-pts,axis=2)
 ok=(status*back>0)&(c<13.0)&(e<13.0)&(error<.41)
 return move,ok[:,0]
def ch(q):
 return cv2.cvtColor(q,cv2.COLOR_RGB2GRAY)
def verify(f,c,base,partial=False):
 file=[imdir/f'F{f}-{i}.webp' for i in range(9)]
 if any(not p.exists() for p in file):
  if partial:return None
  raise ValueError(file)
 seq=[json.loads((raw/f'{f:04d}-{i:02d}.json').read_text()) for i in range(9)]
 xyz=np.array([s['position'] for s in seq])
 mat=np.array([s['rotation'] for s in seq])
 A=xyz[4];B=xyz[5]-A
 assert np.max(np.abs(xyz-(A+np.arange(-4,5)[:,None]*B)))<2.9e-5
 assert np.abs(np.linalg.norm(B)*2-base)<2e-5
 assert np.max(np.abs(mat-mat[4]))<1e-6
 assert len(set(s['frame'] for s in seq))==1 and seq[0]['frame']==f
 assert np.all(np.diff([s['shift_x'] for s in seq])<0)
 pics=[np.asarray(Image.open(p)) for p in file]
 g=[ch(q) for q in pics]
 witness=points(g[4])
 assert len(witness)>100
 masks=[];dp=[]
 for i in [3,5,2,6,1,7,0,8]:
  motions,ok=projs(g[4],g[i],witness)
  masks.append(ok);dp.append(motions)
 valid=np.logical_and(masks[0],masks[1])
 binocular=dp[0][valid]-dp[1][valid]
 x=binocular[:,0]
 y=abs(binocular[:,1])
 assert len(x)>100,(len(x),f)
 ymd=np.percentile(y,[25,50,80,95])
 disparity=np.percentile(x*100/1920,[1,5,50,95,99])
 # A distant fixed line and a swimmer turn in opposite directions across the convergence plane.
 # The other six exposures continue the same motion at different angles.
 agree=[]
 for j,steps in enumerate([2,-2,3,-3,4,-4],2):
  k=valid&masks[j]
  v=np.abs((dp[0]-dp[1])[k,0]*.5*steps-dp[j][k,0])
  agree.append(np.median(v))
 print('View',f,'tracks',len(x),'disparity (%)',disparity.round(2),'vertical px',ymd.round(2),'slope error',np.round(agree,2),flush=True)
 d=dict(f=f,tracks=len(x),dy=ymd.tolist(),dx=disparity.tolist(),errors=[float(z) for z in agree])
 record=pack/(str(f)+'.json')
 record.write_text(json.dumps(d,indent=1))
 # Proof of near and distant color edges. Use mid position of the frozen camera for comparison.
 a,b=g[3],g[5]
 stereo=Image.fromarray(np.dstack([a,b,b]))
 page=Image.new('RGB',(1920,1080+360),'#0b1822')
 page.paste(stereo)
 for j,x in enumerate([0,4,8]):
  img=Image.fromarray(pics[x]).resize((640,360),Image.Resampling.LANCZOS)
  page.paste(img,(640*j,1080))
 page.save(pack/(str(f)+'.jpg'),quality=95,subsampling=0)
 return d
if __name__=='__main__':
 ds=[]
 for row in json.loads((HERE/'plates.json').read_text()):
  item=verify(*row,partial='part' in sys.argv)
  if item is not None:ds.append(item)
 if len(ds)==8:
  print('Kept',sum(d['tracks'] for d in ds),'consistent point tracks.')
