from pathlib import Path
import json
import numpy as np,cv2 as cv
cv.setNumThreads(1)
here=Path.cwd();sw=here/'gathering';pair=(496,497)
def save(img,tag):cv.imwrite(str(sw/(tag+'.jpg')),img,[cv.IMWRITE_JPEG_QUALITY,97])
def scale(im,k):return cv.resize(im,None,fx=k,fy=k,interpolation=cv.INTER_AREA)
def label(a,txt):
 cv.putText(a,str(txt),(7,24),cv.FONT_HERSHEY_PLAIN,1.45,(220,237,254),2,cv.LINE_AA);return a
def series(images,name,cols=2):
 while len(images)%cols:images.append(np.zeros_like(images[0]))
 save(np.vstack([np.hstack(images[j:j+cols]) for j in range(0,len(images),cols)]),name)
seen=json.load(open(here/'salute/seen.json'))
anchors={k:np.array([[x['t'],x['x'],x['y'],x['height']] for x in seen if x['name'].endswith(' '+str(k))],float) for k in pair}
def anchor(f,k=497):
 a=anchors[k]
 return np.array([np.polyval(np.polyfit(a[:,0]-172,col,3),f-172) for col in a[:,1:].T])
def center(f):
 pt=anchor(f)
 return np.rint([pt[0]-8.,pt[1]+2.15*pt[2]]).astype(int)
def read():
 cap=cv.VideoCapture(str(here/'screenings/gallery.mp4'))
 fs=[146,152,158,164,170,176,182,188,194,200,206,212]
 clips=[]
 for i in range(72):
  ok,image=cap.read()
  assert ok
  f=144+i
  cut=image[1180:,2550:]
  cv.imwrite(str(sw/('q38_%d.png'%f)),cut)
  if f in fs:
   p=center(f)-[2550,1180]
   if p[0]>cut.shape[1]-132:p[0]=cut.shape[1]-132
   if p[1]>cut.shape[0]-223:p[1]=cut.shape[0]-223
   frame=cv.getRectSubPix(cut,(264,446),tuple(map(float,p)))
   clips.append(label(frame,f))
   if f in [146,170,188,200]:save(scale(frame,2.),'focus%d'%f)
 cap.release();series(clips,'overview',4)
if __name__=='__main__':read()
