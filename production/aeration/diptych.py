"""Mount two matched Cycles test exposures, without altering the contents of either."""
from PIL import Image,ImageFont,ImageDraw,ImageCms
from pathlib import Path
import sys
src=Path(__file__).resolve().parent;app=src.parent
folder=src/'daily'
proof=sys.argv[1]
def face(f,name='osw',weight=400):
 a=ImageFont.truetype(str(app/'assets'/(name+'.ttf')),f);a.set_variation_by_axes([weight]);return a
before=Image.open(folder/'original'/'461.png').convert('RGB')
after=Image.open(folder/proof/'461.png').convert('RGB')
assert before.size==after.size
w,h=before.size
out=Image.new('RGB',(w+56,2*h+185),'#0c2225')
d=ImageDraw.Draw(out)
d.text((28,22),'Air in the wake',font=face(35,'bask',465),fill='#fff4e0')
d.text((w+28,23),'SUTRO BATHS    /    FRAME 461    /    WATER TEST',font=face(21),fill='#a6bcb7',anchor='ra')
for i,(pic,heading) in enumerate([(before,'Earlier'),(after,'Revised')]):
 y=76+(h+52)*i
 d.text((28,y),heading,font=face(23,'osw',468),fill='#f1be7b')
 out.paste(pic,(28,y+38))
p=app.parent/'outputs'/'Previews'/'Air-in-the-wake.png'
out.save(p,optimize=True,icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())
a=Image.open(p);a.verify();print(p.name,a.size,p.stat().st_size)
