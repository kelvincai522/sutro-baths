"""Project a fixed or tracking window at full resolution for a strip review."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import cv2,numpy as np
from argparse import ArgumentParser
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1]
def read(f,folder='G'):
 return np.memmap(R/'digital'/folder/('%04d.gbr'%f),mode='r',dtype='<u2',shape=(3,2160,3840))
def strip(fs,box1,box2=None,folder='G',cols=4,w=312,dst=R/'previews'/'film-qc.jpg',labels=True):
 if not box2:box2=box1
 h=round(w*box1[3]/box1[2])
 rows=(len(fs)+cols-1)//cols
 out=Image.new('RGB',(w*cols,h*rows),(6,10,14));d=ImageDraw.Draw(out)
 for i,f in enumerate(fs):
  t=i/max(len(fs)-1,1)
  x,y,a,b=map(int,np.round(np.array(box1)*(1.-t)+np.array(box2)*t))
  if w>a or h>b:raise ValueError('Crop should not exceed native resolution')
  x=max(0,min(x,3840-a));y=max(0,min(y,2160-b))
  pix=read(f,folder)[:,y:y+b,x:x+a]
  tile=cv2.merge([cv2.resize(p,(w,h),interpolation=cv2.INTER_AREA) for p in [pix[2],pix[0],pix[1]]])
  img=Image.fromarray(np.uint8(np.float32(tile)*(1./257.)+.5))
  u=i%cols*w;v=i//cols*h
  out.paste(img,(u,v))
  if labels:d.text((u+3,v+3),'%04d'%f,fill='#FFFFFF',stroke_width=1,stroke_fill='#00171C')
 out.save(dst,quality=95,subsampling=0)
if __name__=='__main__':
 p=ArgumentParser()
 p.add_argument('start',type=int)
 p.add_argument('end',type=int)
 p.add_argument('stride',type=int)
 p.add_argument('box',type=str)
 p.add_argument('--to',type=str)
 p.add_argument('--w',type=int,default=312)
 p.add_argument('-c',type=int,default=4)
 p.add_argument('-f',type=str,default='G')
 a=p.parse_args()
 box=lambda s:list(map(int,s.split(','))) if s else None
 strip(range(a.start,a.end+1,a.stride),box(a.box),box(a.to),a.f,a.c,a.w)
