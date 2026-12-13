"""Make printable, aligned stereoscopic windows while keeping a separate full card."""
from register import *
import io
dst=HERE/'imgs'
dst.mkdir(exist_ok=True)
def save(a,path,quality=88):
 pic=Image.fromarray(a,'RGB') if isinstance(a,np.ndarray) else a
 pic.save(dst/path,'WEBP',quality=quality,method=5)
 return (dst/path).stat().st_size
def alter(x,y,sol):
 w,h=sol['size']
 slope,scale,t=sol['linear']
 xy=((x-w*.5)/w,(y-h*.5)/w)
 a,b=xy
 u=sol['center']+scale*a-slope*b
 A,B,C,D,E,F=sol['vert']
 return u,A*a+B*b+C+D*a*a+E*a*b+F*b*b
def obs(sol):
 n=sol['n']
 left,right=halves(n)
 w,h=sol['size'];l,r=0,w;t,b=0,h
 for x in [0.,w]:
  for y in np.linspace(0,h,15):
   dx,dy=alter(x,y,sol)
   if x==0:l=max(l,dx)
   else:r=min(r,w+dx)
 for y in [0.,h]:
  for x in np.linspace(0,w,15):
   dx,dy=alter(x,y,sol)
   if y==0:t=max(t,dy)
   else:b=min(b,h+dy)
 m=10
 l,t=int(l)+m,int(t)+m
 r,b=int(r)-m,int(b)-m
 if n in trim:
  L,T,R,B=trim[n];l+=L;t+=T;r-=R;b-=B
 # Resample a single time into each eye from the original 6005 px scan.
 xx,yy=np.meshgrid(np.arange(l,r,dtype='float32'),np.arange(t,b,dtype='float32'))
 rx,ry=xx,yy
 for it in range(3):
  dx,dy=alter(rx,ry,sol);rx=xx-dx;ry=yy-dy
 assert rx.min()>1 and ry.min()>1 and rx.max()<w-2 and ry.max()<h-2
 left=left[t:b,l:r]
 right=cv2.remap(right,rx,ry,cv2.INTER_LANCZOS4)
 if n in swap:left,right=right,left
 return left,right
def reduce(a,w):
 h=round(w*a.shape[0]/a.shape[1])
 return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.LANCZOS))
def process(sol,press=False):
 n=sol['n']
 from density import fix
 l,r=fix(*obs(sol))
 bsize=l.shape[:2]
 if press:
  size=0
  for i,a in enumerate([l,r]):
   size+=save(reduce(a,1360),f'P{n}-{i}.webp',87)
  orig=imread(n)
  orig.thumbnail((2240,1203),Image.Resampling.LANCZOS)
  size+=save(orig,f'P{n}-full.webp',88)
  size+=save(reduce(l,244),f'P{n}-thumb.webp',85)
  print(n,bsize,size,flush=True)
 af,bf=reduce(l,500),reduce(r,500)
 g1=mono(af);g2=mono(bf)
 rgb=np.dstack((g1,g2,g2))
 test=Image.fromarray(np.hstack([af,rgb,bf]))
 test.save(WORK/f'{n}.jpg',quality=96,subsampling=0)
 li,ri=mono(l),mono(r)
 key=lambda u:cv2.GaussianBlur(u,(0,0),1)
 compare=np.dstack((key(li),key(ri),key(ri)))
 crop=Image.fromarray(compare)
 crop.thumbnail((1140,1160),Image.Resampling.LANCZOS)
 crop.save(WORK/f'{n}-anaglyph.jpg',quality=94,subsampling=0)
 lo=reduce(l,320);ro=reduce(r,320)
 st=int(lo.shape[0]);adj=(360-st)//2
 cover=Image.new('RGB',(652,386),'#122225')
 cover.paste(Image.fromarray(lo),(0,adj))
 cover.paste(Image.fromarray(ro),(332,adj))
 ImageDraw.Draw(cover).text((8,361),f'{n}    {bsize[1]} x {bsize[0]}',fill='#edc383')
 return cover
trim={}
swap=[]
if __name__=='__main__':
 sols=json.loads((WORK/'solutions.json').read_text())
 out=Image.new('RGB',(1312,386*7),'#0e1313')
 for j,s in enumerate(sols):
  if 'only' in sys.argv and not str(s['n']) in sys.argv:continue
  if 'center' in s and s['n'] in [34,35,39,40,42]:s['center']=(s['dx'][0]+s['dx'][-1])*.47+s['dx'][2]*.06
  pic=process(s,'press' in sys.argv)
  out.paste(pic,((j%2)*658,(j//2)*386))
 out.save(WORK/'pages.jpg',quality=92)
