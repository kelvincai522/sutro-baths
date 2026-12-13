"""Export exact native frames from the graded camera reel, with a contact sheet."""
from pathlib import Path
from hashlib import sha256
import json,time,os,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageCms
d=Path(__file__).resolve().parent;root=d.parent
out=root.parent/'outputs'/'Previews'
desk=d/'stills';desk.mkdir(exist_ok=True)
icc=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
shot=[(33,'G','Light through the ironwork'),(302,'G-prior-delta','By the springboards'),(413,'G','The descent'),(425,'G','First spray'),(457,'G','Under the swimmer'),(493,'G','Looking up through the water'),(592,'G-earlier','Back at the surface'),(721,'G-prior-delta','The long slide'),(823,'G-prior-delta','From the high board'),(980,'G','The clock gallery'),(103,'StrandDayP','Over the breakwater'),(272,'StrandDayP','Beside the western windows')]
def pixels(u):
 no,src,name=u
 for folder in [src]+(['G-prior-pond'] if no in range(433,505) else []):
  f=root/'digital'/folder/(f'{no:04d}.gbr')
  if f.is_file():break
 record=json.loads(f.with_suffix('.json').read_text())
 v=f.read_bytes()
 assert len(v)==3840*2160*6 and record['frame']==no and sha256(v).hexdigest()==record['crc']
 a=np.frombuffer(v,dtype='<u2').reshape(3,2160,3840)
 rgb=np.uint8(np.float32(a[[2,0,1]]).transpose(1,2,0)/257.+.5)
 im=Image.fromarray(rgb)
 seq=shot.index(u)+1
 path=desk/('%02d.jpg'%seq)
 im.save(path,quality=96,subsampling=0,icc_profile=icc,optimize=True)
 print(seq,no,name,record.get('src',record.get('scene')),flush=True)
 return im,dict(n=no,name=name,time=record['time'][3:],id='%02d'%seq,sha=sha256(path.read_bytes()).hexdigest(),source=record['crc'],which=record.get('src',record.get('scene')))
def font(kind,n):return ImageFont.truetype(str(root/'guide'/'type'/(kind+'.ttf')),n)
def sheet():
 w=704;h=w*9//16;gap=16;mar=36;band=50;step=h+band
 W=mar*2+gap+w*2;H=138+step*6+45
 can=Image.new('RGB',(W,H),'#101819');pen=ImageDraw.Draw(can)
 gold='#e2ba84';ink='#fff5e4';mute='#b9cfcc'
 pen.text((mar,21),'Sutro Baths',font=font('bask525',64),fill=ink)
 pen.text((mar,99),'SAN FRANCISCO    /    AROUND 1900',font=font('osw400',19),fill=gold)
 pen.text((W-mar,53),'CAMERA FRAMES    /    FIRST SCREENING',font=font('osw525',23),anchor='rm',fill=gold)
 pen.text((W-mar,110),'3840 × 2160      •      24 fps',font=font('osw400',20),anchor='rm',fill=mute)
 rec=[]
 for j,u in enumerate(shot):
  photo,context=pixels(u);rec.append(context)
  x=mar+(j%2)*(gap+w);y=138+j//2*step
  can.paste(photo.resize((w,h),Image.Resampling.LANCZOS),(x,y))
  del photo
  pen.text((x,y+h+18),context['id'],font=font('osw525',18),fill=gold,anchor='lm')
  pen.text((x+34,y+h+19),context['name'],font=font('bask525',23),fill=ink,anchor='lm')
  pen.text((x+w,y+h+18),('SHORE   ' if j>=10 else 'HALL   ')+context['time'],font=font('osw400',18),anchor='rm',fill=mute)
 pen.line((mar,H-44,W-mar,H-44),fill='#394849')
 pen.text((mar,H-24),'FRAMES 01–10    /    THE BATHS                                        FRAMES 11–12    /    THE PACIFIC SHORE',font=font('osw400',16),fill=mute,anchor='lm')
 pen.text((W-mar,H-24),'WORK IN PROGRESS',font=font('osw400',16),anchor='rm',fill=gold)
 can.save(d/'dailies.jpg',icc_profile=icc,quality=95,subsampling=0)
 (d/'dailies.json').write_text(json.dumps(rec,indent=2,ensure_ascii=False))
if __name__=='__main__':sheet()
