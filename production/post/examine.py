"""Inspect frame differences at native resolution and at screening size."""
from grade import *
from PIL import Image
def cropstack(frames,boxes,dest,folder='F',mag=1.):
 crops=[]
 for f in frames:
  a=read16(f,folder)
  chunks=[]
  for x,y,w,h in boxes:
   z=a[y:y+h,x:x+w]
   chunks.append(z)
  col=np.concatenate(chunks,axis=0)
  crops.append(col)
 out=np.concatenate(crops,axis=1)
 if mag!=1.:out=cv2.resize(out,None,fx=mag,fy=mag,interpolation=cv2.INTER_NEAREST)
 write(ROOT/'previews'/(dest+'.png'),out)
def streaks(frames,rows,dest):
 stripes=[[] for i in rows]
 for f in frames:
  a=read16(f)
  for i,(x,y,w) in enumerate(rows):stripes[i].append(a[y:y+1,x:x+w])
 joined=np.concatenate([np.concatenate(stripe,axis=0) for stripe in stripes],axis=0)
 out=cv2.resize(joined,None,fx=1,fy=3,interpolation=cv2.INTER_NEAREST)
 write(ROOT/'previews'/(dest+'.png'),out)
if __name__=='__main__':
 cropstack([1,2,3,4],[(2100,1089,353,216),(1524,109,353,226),(1320,1751,353,226),(3157,1279,353,226)],'keymotion')
 streaks(range(1,25),[(1580,121,1152),(1220,371,1152),(2277,921,1152),(2441,1160,1152),(1696,1488,1152),(1056,1922,1152)],'tracks')
