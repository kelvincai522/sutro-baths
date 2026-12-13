"""Matched detail crops from the same camera, using the local 3D test scene."""
from PIL import Image, ImageCms, ImageDraw, ImageFont
from pathlib import Path
f=Path(__file__).resolve().parent
out=f.parents[1]/'outputs'/'Previews'/'Below-the-rail.png'
def face(s,n='osw',fw=478):
 font=ImageFont.truetype(str(f.parent/'assets'/(n+'.ttf')),s)
 font.set_variation_by_axes([fw])
 return font
pale='#fcf8e9';cool='#afd4cf';gold='#f5bf79'
page=Image.new('RGB',(1372,943),'#0c2225')
d=ImageDraw.Draw(page)
d.text((32,19),'The stones below the rail',font=face(41,'bask',445),fill=pale)
d.text((1340,34),'SUTRO BATHS    /    SOUTH BREAKWATER',font=face(16),fill=cool,anchor='ra')
chk=[]
for col,(label,tag) in enumerate([('Earlier','sand'),('Revised','roundA')]):
 x=32+col*665
 d.text((x,86),label,font=face(23),fill=gold)
 for row,n in enumerate([121,159]):
  im=Image.open(f/(tag+str(n)+'.png')).convert('RGB')
  crop=im.crop((68,73,711,430))
  y=128+row*375
  page.paste(crop,(x,y));chk.append(((x,y,x+643,y+357),crop.tobytes()))
d.text((31,881),'Two camera positions, 38 frames apart. The boulder just below the timber now has a different shape, fracture pattern and colour.',font=face(21),fill=cool)
page.save(out,optimize=True,icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())
reopen=Image.open(out)
assert all(reopen.crop(box).tobytes()==check for box,check in chk)
print(out.name,reopen.size)
