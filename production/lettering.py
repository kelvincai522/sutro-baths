"""Original artwork for enamel signs and porcelain dial. Metric aspect ratios."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from math import *
import numpy as np,random,os
from functools import lru_cache
art=Path('art')
@lru_cache(None)
def face(n,size,weight=700):
 f=ImageFont.truetype('assets/'+n+'.ttf',size)
 try:f.set_variation_by_axes([weight])
 except: pass
 return f
def line(im,txt,x,y,w,h,ff='osw',c='#fff6e5',weight=630):
 f=face(ff,int(max(80,h*1.28)),weight);l,t,r,b=f.getbbox(txt)
 mask=Image.new('L',(r-l+6,b-t+6),0)
 d=ImageDraw.Draw(mask)
 d.text((3-l,3-t),txt,fill=255,font=f)
 width=min(w,h*mask.width/mask.height*1.55)
 height=min(h,w*mask.height/mask.width*1.6)
 mask=mask.resize((int(width),int(height)),Image.Resampling.LANCZOS)
 im.paste(c,(int(x-width/2),int(y-height/2),int(x-width/2)+mask.width,int(y-height/2)+mask.height),mask)
def seal(im,key,seed,weather=3):
 arr=np.array(im,dtype='f')
 h,w=arr.shape[:2]
 r=np.random.default_rng(seed)
 low=r.normal(0,weather,(max(2,h//42),max(2,w//42))).astype('f')
 v=np.array(Image.fromarray(low).resize((w,h),Image.Resampling.BICUBIC))
 v+=r.normal(0,weather*.8,(h,w))
 arr+=v[:,:,None];arr=np.uint8(np.clip(arr,0,255))
 Image.fromarray(arr).save(art/(key+'.jpg'),quality=98,subsampling=0)
def star(d,x,y,r,c,points=8):
 d.polygon([(x+r*cos(i*pi/points)*(.32 if i%2 else 1),y+r*sin(i*pi/points)*(.32 if i%2 else 1)) for i in range(2*points)],fill=c)
g='#ead4a2';j='#154645';r='#8a2a1f';iv='#f6ecd2';char='#292a24'
def sign(key,words,aspect=5,base=j,ink=iv,ff='osw',border=True,orn=False):
 w=2048 if aspect>=3 else 1400;h=int(w/aspect);im=Image.new('RGB',(w,h),base)
 d=ImageDraw.Draw(im)
 t=int(h*.046);u=max(2,int(h*.013))
 if border:
  d.rounded_rectangle((t,t,w-t,h-t),radius=int(t*.75),outline=ink,width=u)
  if orn:
   u1=u+2*t
   d.rounded_rectangle((u1,u1,w-u1,h-u1),radius=t,outline='#cfa764',width=max(2,u//2))
   for x in [h*.5,w-h*.5]:
    star(d,x,h*.5,h*.18,'#ddac63')
    for y in [.21,.79]:d.ellipse((x-u,h*y-u,x+u,h*y+u),fill=g)
   for y in [.17,.83]:
    d.line((h*.82,y*h,h*1.43,y*h),fill='#f9d286',width=u)
    d.line((w-h*1.43,y*h,w-h*.82,y*h),fill='#f9d286',width=u)
 if isinstance(words,str):words=[words]
 for i,s in enumerate(words):
  scale=(.85 if not orn else .73)/len(words)
  line(im,s,w/2,h*(.5+(i-(len(words)-1)*.5)*scale),w-((1.65 if orn else .3)*h),h*scale*.79,ff,ink)
 seal(im,key,h+len(key))
sign('main','SUTRO  BATHS',6.3,'#163b3b','#f2d49a','bask',True,True)
sign('south','SUTRO  BATHS  &  MUSEUM',9,'#18403f','#ecc580','bask',True,True)
sign('only','FOR  LADIES  ONLY',8.8,'#194a48',iv,'bask')
sign('caution',['ALL PERSONS USING','HIGH DIVES, TRAPEZES,','SPRING BOARDS & SLIDES','DO SO AT THEIR OWN RISK.'],2.0,iv,char,'osw')
sign('nosmoke','NO  SMOKING.',5.4,'#322b25',iv)
sign('diving','NO DIVING FROM RAILINGS',8.55,iv,r)
sign('diving2','NO DIVING',4.5,r,iv)
sign('cafe','CAFE  &  RESTAURANT',7.9,'#522918','#f7dba4','bask',True,True)
sign('men','GENTLEMEN',6.22,'#304848',g,'bask')
sign('ladies','LADIES',4.3,'#304848',g,'bask')
sign('towels','TOWELS',4.7,'#243739',iv,'bask')
sign('exits','TO  THE  BATHS',6.8,'#1d3731',iv,'bask')
sign('charge','LIFE  SAVER',6,'#8a422a',iv)
for n in range(1,8):
 sign('tank'+str(n),'No. '+str(n),2.15,'#f9ecd3','#193832','bask')
for n in [2,3,4,5,6,7,8,9]:
 sign('d'+str(n),str(n)+'  FT. DEEP.',4.6,'#f7f2df','#1a3133','osw')
for n in [60,70,75,80,85,90,100]:
 sign('heat'+str(n),str(n)+'°  FAHR.',4.6,'#f2ebd7','#2e4d4a','osw')
for n in range(1,10):sign('num'+str(n),str(n),1,iv,'#173931','bask')
def dial():
 S=2048;ctr=S/2;im=Image.new('RGB',(S,S),'#f2e7cb');d=ImageDraw.Draw(im)
 def ring(R,w,col):
  d.ellipse((ctr-R,ctr-R,ctr+R,ctr+R),outline=col,width=w)
 for R,w in [(1000,12),(971,3),(881,5),(657,3),(645,5),(116,5),(78,8)]:ring(R,w,'#30352f')
 for i in range(60):
  a=pi*i/30
  x,y=sin(a),-cos(a)
  R=901 if i%5==0 else 930
  d.line((ctr+x*R,ctr+y*R,ctr+x*964,ctr+y*964),fill=char,width=16 if i%5==0 else 6)
 for i,s in enumerate('XII I II III IIII V VI VII VIII IX X XI'.split()):
  a=pi*i/6; x=ctr+sin(a)*767;y=ctr-cos(a)*767
  patch=Image.new('RGB',(416,416),'#f2e7cb')
  line(patch,s,208,208,275,158,'bask','#1b302f',650)
  mask=Image.eval(patch.split()[0],lambda v: max(0,min(255,(240-v)*2)))
  mask=mask.rotate(-i*30,resample=Image.Resampling.BICUBIC)
  im.paste('#1c2523',(int(x-208),int(y-208),int(x-208)+416,int(y-208)+416),mask)
 line(im,'SUTRO  BATHS',1024,739,694,82,'bask','#37322a')
 line(im,'SAN FRANCISCO',1024,1350,478,53,'bask','#37322a')
 for offset in [-164,164]:star(d,ctr+offset,ctr+260,23,'#826136')
 d.line((905,1284,1143,1284),fill='#855f36',width=5)
 seal(im,'clock',234,2)
dial()
def patches():
 for k,two in [('sutro',['SUTRO','BATHS']),('guard',['LIFE','SAVER'])]:
  im=Image.new('RGB',(1296,582),'#000000')
  for j,s in enumerate(two):
   line(im,s,648,140+303*j,1120,232,'bask','#ffffff')
  im.convert('L').save(art/(k+'.png'))
patches()
