from exposure import *
sc=Scene('westwind')
def proof():
 cols=8;w,h=231,141;dx=3
 result=Image.new('RGB',(cols*(w+dx)+24+dx,5*(h+dx)+125),(18,33,46));draw=ImageDraw.Draw(result)
 def font(sz,b=False):
  try:return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',sz)
  except:return ImageFont.load_default()
 for n,(group,frames,title) in enumerate([([0,1],[83,86,89,96,100,104,109,115],'Over the rock'),([2,3,4],[224,228,235,241,248,260,268,280],'Along the swell')]):
  y=(14 if n==0 else 67+2*(h+dx))
  draw.text((14,y),title,font=font(19,True),fill='#e7eef6')
  draw.text((231,y+1),'Camera-space geometry samples     /     24 fps     /     0.247-frame shutter     /     enlarged crops',font=font(16),fill='#a6c2d2')
  y+=32
  for row,i in enumerate(group):
   for c,f in enumerate(frames):
    x=14+(w+dx)*c;a=y+row*(h+dx)
    frame=exposure(sc,i,f,w,h,aa=2,steps=18,zoom=2.06 if n==0 else 2.78)
    result.paste(pict(frame),(x,a))
    draw.text((x+8,a+4),'Gull %d    F%d'%(i+1,f),font=font(13),fill='#223746')
 result.save(HERE/'gulls.png')
proof()
