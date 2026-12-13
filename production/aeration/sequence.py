"""Print a short sequence from two full-width proof exposures."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageCms
d=Path(__file__).resolve().parent;root=d.parent
def font(n,k,w):
 t=ImageFont.truetype(str(root/'assets'/(k+'.ttf')),n);t.set_variation_by_axes([w]);return t
a,b=[Image.open(d/'daily'/'pond'/(str(k)+'.png')).convert('RGB') for k in (456,461)]
assert a.size==b.size
w,h=a.size
canvas=Image.new('RGB',(w+48,2*h+168),'#0a2228');draw=ImageDraw.Draw(canvas)
draw.text((24,15),'The catch',font=font(36,'bask',452),fill='#fff4e0')
draw.text((w+24,23),'SUTRO BATHS    /    UNDERWATER STUDY',font=font(17,'osw',483),fill='#9ec9c6',anchor='ra')
for i,(im,t) in enumerate([(a,'456     •     Entry'),(b,'461     •     Drawing the water back')]):
 y=66+i*(h+48)
 draw.text((24,y),t,font=font(20,'osw',467),fill='#f3bc7a')
 canvas.paste(im,(24,y+33))
f=root.parent/'outputs'/'Previews'/'The-catch.png'
canvas.save(f,optimize=True,icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())
check=Image.open(f)
for i,im in enumerate([a,b]):
 y=99+i*(h+48)
 assert check.crop((24,y,24+w,y+h)).tobytes()==im.tobytes()
print(f,check.size)
