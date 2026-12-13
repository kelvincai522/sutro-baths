from chart import *
from flights import flight
import cv2
cv2.setNumThreads(1)
t=cv2.VideoCapture('screenings/gull.mp4')
frames=np.arange(86,122)
pos,A,air,hz,w=flight(0,frames)
clips=[]
for f,p in zip(frames,pos):
 ok,q=t.read();assert ok
 u,v=camera(camvec(f,1280),p[None])[0].round().astype(int)
 if f in (102,106,108,110,112,113,115,116,117,118,119,120):
  clips.append(cv2.resize(q[v-20:v+20,u-39:u+39],(234,120),interpolation=cv2.INTER_NEAREST))
cv2.imwrite('windows/strand/gull-detail.png',np.vstack([np.hstack(clips[i:i+4]) for i in range(0,12,4)]))
