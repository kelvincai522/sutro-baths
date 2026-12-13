import numpy as np,sys
from PIL import Image,ImageDraw
out=Image.new('RGB',(252*5,360*2),(21,28,31))
for k in range(2):
 s=1 if k==0 else -1
 d=np.load('pummel/bank%d.npz'%k)
 t=d['f']
 g=d['g'].astype(float)
 if len(sys.argv)>1:g+=np.load('pummel/'+sys.argv[1]+str(k)+'.npy')
 r=np.hypot(g[:,:,0],g[:,:,2])
 y=-g[:,:,1]*s;z=.148-r
 h=np.arctan2(z[0],y[0])
 print(k,g.shape,d['faces'].shape)
 for i,p in enumerate([-.75,.03,.85,1.5,2.1]):
  m=np.argmin(abs(t-595.68-p-.943*k))
  a=Image.new('RGB',(252,360),(23,34,40));q=ImageDraw.Draw(a)
  px,py=92,112
  q.ellipse((px-43,py-43,px+43,py+43),fill=(84,67,42),outline=(181,107,41))
  for j,(b,c) in enumerate(zip(y[m],z[m])):
   v=px+round(b*2000);w=py-round(c*2000)
   if v<0 or w<0 or v>250 or w>359:continue
   hue=int(245*np.clip((h[j]+1.5)/4.5,0,1))
   q.ellipse((v-1,w-1,v+1,w+1),fill=(254,51,34) if np.hypot(b,c)<.0215 else (hue,183,226))
  q.text((5,6),str(t[m]))
  out.paste(a,(252*i,360*k))
out.save('pummel/palms.png')
