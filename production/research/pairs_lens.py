import cv2,numpy as np,os,sys
from pathlib import Path
ref=Path(__file__).resolve().parent/'ref'
def read(n):return cv2.imread(str(ref/('N%02d.jpg'%n)),0)
sift=cv2.SIFT_create(nfeatures=4200,nOctaveLayers=4)
cv2.setNumThreads(2)
def similar(i,j):
 a,b=map(read,[i,j]);x,da=sift.detectAndCompute(a,None);y,db=sift.detectAndCompute(b,None)
 mat=cv2.BFMatcher()
 k=mat.knnMatch(da,db,k=2);m=[p for p,q in k if p.distance<.73*q.distance];pt1=np.float32([x[p.queryIdx].pt for p in m]);pt2=np.float32([y[p.trainIdx].pt for p in m])
 if len(m)<4:return (i,j,len(m),'unrelated')
 H,active=cv2.findHomography(pt1,pt2,cv2.RANSAC,2.42)
 if H is None:return (i,j,len(m),'no transformation')
 r=cv2.perspectiveTransform(pt1[:,None,:],H)[:,0]
 v=np.linalg.norm(r-pt2,axis=1)
 tile=cv2.warpPerspective(a,H,(b.shape[1],b.shape[0]))
 mask=(tile>.5)&(tile<248)&(b<248)
 corr=np.corrcoef(tile[mask],b[mask])[0,1]
 return (i,j,len(m),len(v[v<2.42]),np.round(np.percentile(v,[25,50,90]),3).tolist(),round(float(corr),4))
for ij in [(2,23),(24,25),(26,45),(1,6),(40,43),(32,51),(42,54),(33,62),(41,42)]:
 print(*similar(*ij))
