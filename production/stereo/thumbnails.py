from pathlib import Path
from PIL import Image, ImageDraw
import json
p=Path(__file__).resolve().parent
out=Image.new("RGB",(1560,1500),(35,31,31))
d=ImageDraw.Draw(out)
for j,f in enumerate(sorted((p/'library').glob('*.json'))):
 obj=json.loads(f.read_text())
 key=obj['resources'][0]['item']
 k=int(key[-2:])-33
 im=Image.open(p/'originals'/(key+'.tif'))
 im.thumbnail((512,280),Image.Resampling.LANCZOS)
 x,y=(k%3)*520,(k//3)*300
 out.paste(im,(x,y))
 desc=obj['item']['title']
 print(key, f.stem, desc[:110],obj['item'].get('created_published_date',''))
 d.text((x+4,y+279),key+'  '+desc[:86],fill='#f6efcb')
out.save(p/'cards.jpg',quality=92)
