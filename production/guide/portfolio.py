"""The print gallery. Stills use the same camera and lighting with a short exposure."""
from pathlib import Path
import math,os,sys
root=Path(__file__).resolve().parents[1]
out=root.parent/'outputs'
sys.path.insert(0,str(root/'post'))
from prints import *
from PIL import Image,ImageDraw,ImageFont
slate='#0a1a1f'
paper='#fff6e2'
blue='#a1bbb9'
sun='#ecbf79'
muted='#546869'
line='#567477'
def face(k,z=42,w=None):
 f=ImageFont.truetype(str(root/'assets'/(k+'.ttf')),z)
 if w:f.set_variation_by_axes([w])
 return f
def lettering(x,y,s,font,spacing,fill,edge='l',anchor='s'):
 if edge=='r':x-=sum(font.getlength(c) for c in s)+spacing*(len(s)-1)
 if edge=='c':x-=(sum(font.getlength(c) for c in s)+spacing*(len(s)-1))*.5
 for c in s:
  d.text((x,y),c,font=font,fill=fill,anchor='l'+anchor)
  x+=font.getlength(c)+spacing
def arch(x0,y0,z=1,color=sun):
 # A small fanlight above three waves.
 hi=3
 temp=Image.new('RGBA',(hi*240,hi*200))
 p=ImageDraw.Draw(temp)
 def line(xys,w=4):p.line([((120+x)*hi,(100+y)*hi) for x,y in xys],fill=color,width=hi*w,joint='curve')
 def a(r,t):return (r*math.sin(t),14-r*.93*math.cos(t))
 for r in [100,88,32]:
  line([a(r,i*math.pi/200) for i in range(-100,101)],3)
 for i in range(-6,7):
  q=i*math.pi/12
  line([a(32,q),a(88,q)],3)
  if i<6:line([a(88,q),a(65,q+math.pi/24),a(88,q+math.pi/12)],2)
 line([(-108,14),(-24,14),(0,-6),(24,14),(108,14)],4)
 for i,w in enumerate([97,76,54]):
  line([(x,31+16*i+5.5*math.cos(x*math.pi/34)) for x in range(-w,w+1)],4)
 temp=temp.resize((int(240*z),int(200*z)),Image.Resampling.LANCZOS)
 canvas.paste(temp,(round(x0-120*z),round(y0-100*z)),temp)
def timecode(f):
 return f'{(f-1)//1440:02d}:{(f-1)//24:02d}:{(f-1)%24:02d}'
def timeprint(f):
 return f"{((f-1)//24):02d}″{(f-1)%24:02d}"
g=55
m=113
cw=1200
ch=675
rh=802
y0=343
w=2*m+3*cw+2*g
h=y0+rh*4+100
canvas=Image.new('RGB',(w,h),slate)
d=ImageDraw.Draw(canvas)
arch(m+130,169,1.22)
d.line((m+310,67,m+310,260),fill=muted,width=2)
lettering(m+373,218,'Sutro Baths',face('bask',141,508),0,paper)
lettering(w-m,147,'SAN FRANCISCO   /   CIRCA 1900',face('osw',50,476),8,sun,'r')
lettering(w-m,227,'Twelve stills from the film',face('bask',48),0,blue,'r')
d.line((m,292,w-m,292),fill=muted,width=3)
for i,(f,(n,name)) in enumerate(ss.items()):
 x=m+i%3*(cw+g);y=y0+i//3*rh
 img=Image.open(MUSEUM/title(f))
 assert img.size==(3840,2160)
 canvas.paste(img.resize((cw,ch),Image.Resampling.LANCZOS),(x,y))
 y+=ch
 lettering(x,y+66,n,face('osw',47,518),2,sun)
 d.line((x+81,y+25,x+81,y+69),fill=muted,width=3)
 d.text((x+111,y+66),name,font=face('bask',47),fill=paper,anchor='ls')
 lettering(x+cw-1,y+65,timecode(f),face('osw',40,390),3,blue,'r')
d.line((m,h-103,w-m,h-103),fill=muted,width=2)
lettering(m,h-40,'A 3D RECONSTRUCTION',face('osw',36,448),6,blue)
lettering(w-m,h-40,'BLENDER   /   CYCLES      •      3840 × 2160      •      24 FPS',face('osw',36,416),4,blue,'r')
icc=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
canvas.save(out/'Sutro-Baths-gallery.jpg',quality=95,optimize=True,subsampling=0,icc_profile=icc)
canvas.thumbnail((1296,1296),Image.Resampling.LANCZOS)
canvas.save(root/'previews'/'folio.jpg',quality=94,subsampling=0)
