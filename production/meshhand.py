from contactbalcony import *
import cv2
def draw(k=136,j=9,add=None,tag='before'):
 u,b,player=info(k)
 xyz,rot,f,sel=transform(b,j)
 mask=player['w'][:,j]>120
 R=xyz[f].copy();R[0]=0.
 src=player['v'][mask].astype(float)
 delta=np.load('geometry/close/liveliness%d.npz'%k) if k!=144 else None
 adj=delta['bodybase'][mask]+delta['body'][mask]*.73 if delta else np.zeros_like(src)
 if add is not None:adj+=add[mask]
 q=(src+adj-b.sk[j,0])@rot[f].T+R
 im=np.zeros((680,1230,3),np.uint8)
 im[:]=18
 def line(i,j):cv2.line(im,i,j,(48,45,46),1,cv2.LINE_AA)
 a,bp,c=xyzmm(q).T
 for x in range(0,1230,40):line((x,0),(x,680))
 for y in range(0,680,40):line((0,y),(1229,y))
 cv2.rectangle(im,(0,3),(430,260),(26,60,77),-1)
 cv2.rectangle(im,(688,320),(1228,548),(32,64,81),-1)
 cv2.rectangle(im,(411,320),(565,548),(32,64,81),-1)
 def dot(x,y,color):cv2.circle(im,(int(x),int(y)),2,color,-1,cv2.LINE_AA)
 for x,y,z in sorted(zip(a,bp,c),key=lambda p:p[2]):
  color=tuple(np.clip([160-x*1.4,121+z*1.24,132+x*1.65],40,250))
  dot(200+x*3,20-y*3,color);dot(200+x*3,320-z*4,color) if False else None
  dot(928+y*3,320-z*4,color)
  dot(495+x*2.5,320-z*4,color)
 cv2.imwrite(f'previews/palm{k}-{j}-{tag}.png',im)
if __name__=='__main__':draw()
