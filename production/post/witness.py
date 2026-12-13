"""Inspect the join between two camera rolls. No changes to any master.

Follow moving features across the edit in both directions. Compare the
prediction error at the join with the errors one step earlier and later.
A break in a moving object, reflected light or motion blur leaves a
spatially localized residual. Occlusions are kept in the review images.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import numpy as np, cv2, json, argparse
from transfer import verify
from exposures import master,rolls
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(2)
HOME=Path(__file__).resolve().parents[1]
DEST=HOME/'edit'/'checks'
DEST.mkdir(parents=True,exist_ok=True)
W,H=1280,720
FS={k:ImageFont.truetype(str(HOME/'assets'/'osw.ttf'),k) for k in (16,20)}
class Sample:
 def __init__(self,s,f,checked):
  m,data=verify(f,s)
  if checked: assert master(f,m['src'],m['samples'])
  self.src=m['src']
  self.f=f
  self.crc=m['crc']
  raw=np.frombuffer(data,dtype='<u2').reshape(3,2160,3840)
  a=np.uint8((np.asarray(raw[[2,0,1]],dtype='f')/257.+.5).transpose(1,2,0))
  self.small=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
  self.luma=cv2.cvtColor(self.small,cv2.COLOR_RGB2GRAY)
  self.data=cv2.GaussianBlur(self.small.astype('f'),(5,5),.76)
  self.hi=np.asarray(a)
  self.mean=np.mean(self.luma)
def mapat(x):return lambda a:cv2.remap(a,x,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
rows,cols=np.mgrid[:H,:W].astype('f')
grid=np.stack((cols,rows),-1)
def inside(x):
 return np.minimum.reduce((x[...,0],x[...,1],W-x[...,0],H-x[...,1]))>9
def mag(a):return cv2.magnitude(a[...,0],a[...,1])
def fields(i,j):
 flow=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
 flow.setFinestScale(0)
 uv=flow.calc(i.luma,j.luma,None)
 pos=grid+uv
 sample=mapat(pos)
 dist=np.sqrt(np.mean((i.data-sample(j.data))**2,axis=2))
 return pos,dist
def blur(x,s=3):return cv2.GaussianBlur(x,(0,0),s)
def measure(a,b):
 ab,ea=fields(a,b);ba,eb=fields(b,a)
 remap=mapat(ab)
 delta=mag(grid-remap(ba));speed=mag(ab-grid)
 ok=inside(ab) & inside(grid)
 err=np.minimum(ea,remap(eb))
 err[~ok]=0.
 good=ok & (delta<1.75+speed*.07)
 layer=np.minimum(err,65.)
 fine=blur(layer*good,3)
 return dict(ab=ab,ba=ba,err=err,speed=speed,fine=fine,
   data=dict(mean=float(np.mean(err[ok])),q99=float(np.percentile(err[ok],99)),
   pass_mean=float(np.mean(err[good])),coverage=float(good.mean()),translation=float(np.median(speed[good])),accum=float(fine.max())))
def summary(label,swatch,points,arr,rank):
 a,b,c,d=swatch
 dst=Image.new('RGB',(1360,238+268*len(points)),'#112526')
 brush=ImageDraw.Draw(dst)
 def title(x,y,txt,col='#f3c56e'):brush.text((x,y),txt,fill=col,font=FS[16])
 for i,img in enumerate(swatch):
  x=i*340
  dst.paste(Image.fromarray(img.small).resize((340,191),Image.Resampling.LANCZOS),(x,35))
  title(x+11,6,f'{img.f:04d}    {img.src}')
 for step,(x,y) in enumerate(points):
  origin=238+step*268
  vals=[arr[0]['ba'][y,x],grid[y,x],arr[1]['ab'][y,x],None]
  tx,ty=np.rint(vals[2]).astype(int)
  vals[3]=arr[2]['ab'][np.clip(ty,0,H-1),np.clip(tx,0,W-1)]
  for i,img in enumerate(swatch):
   l,t=np.rint(3*vals[i]).astype(int)
   l=np.clip(l,168,3840-168);t=np.clip(t,116,2160-116)
   dst.paste(Image.fromarray(img.hi[t-116:t+116,l-168:l+168]),(i*340+2,origin+26))
   title(i*340+10,origin-1,f'{l}, {t}',('#dce7db' if i<1 or i>2 else '#edbc7a'))
  title(553,origin-1,'+ %.2f'%rank[y,x])
 dst.save(DEST/(label+'.jpg'),quality=96,subsampling=0)
def check(folder,f,official=True,forced=False):
 files=[HOME/'digital'/folder/('%04d.gbr'%i) for i in range(f-4,f+4)]
 if any(not x.with_suffix('.json').exists() for x in files):
  print(f,'Waiting',flush=True);return False
 sig=[json.loads(x.with_suffix('.json').read_text())['crc'] for x in files]
 label=folder.split('/')[-1]+'-%04d'%f
 out=DEST/(label+'.json')
 if not forced and out.is_file() and sig==json.loads(out.read_text())['frames']:
  print(f,'Checked previously');return True
 seq=[Sample(name,f-4+i,official) for i,name in enumerate(files)]
 result=[measure(a,b) for a,b in zip(seq,seq[1:])]
 pre,jump,post=result[2:5]
 m1=mapat(pre['ba'])(pre['fine'])
 m2=mapat(jump['ab'])(post['fine'])
 m3=jump['fine']
 win=inside(jump['ab'])&inside(pre['ba'])&inside(mapat(jump['ab'])(post['ab']))
 rank=blur(np.maximum(0.,m3-.48*(m1+m2)-1.5),2)*win
 # include the strongly occluded regions, but at reduced weight
 rank+=blur(np.maximum(0.,np.minimum(jump['err'],60.)-np.maximum(mapat(pre['ba'])(pre['err']),mapat(jump['ab'])(post['err']))-3.),5)*win*.22
 base=rank.copy()
 points=[]
 for _ in range(4):
  y,x=np.unravel_index(np.argmax(base),base.shape)
  points.append((int(x),int(y)))
  cv2.circle(base,(x,y),136,0.,-1)
 deltas=np.diff([s.mean for s in seq])
 level=deltas[3]-.5*(deltas[2]+deltas[4])
 stats=[a['data'] for a in result]
 factors={k:float(round(stats[3][k]/(.0001+np.median([row[k] for m,row in enumerate(stats) if m!=3])),4)) for k in stats[0]}
 vals=[round(float(rank[y,x]),3) for x,y in points]
 summary(label,seq[2:6],points,result[2:5],rank)
 record=dict(start=f,frames=sig,rolls=[s.src for s in seq],level=round(float(level),4),ratio=factors,details=stats,points=points,excess=vals)
 out.write_text(json.dumps(record,indent=2))
 print(f,seq[3].src,seq[4].src,'delta Y',record['level'],'rel',factors,'peaks',vals,flush=True)
 return True
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('at',nargs='*',type=int)
 ap.add_argument('--folder',default='G')
 ap.add_argument('--more',action='store_true')
 ap.add_argument('--force',action='store_true')
 ap.add_argument('--final',action='store_true')
 args=ap.parse_args()
 if not args.at:
  cut=rolls()[1]
  args.at=[f for f in range(2,1441) if cut[f]!=cut[f-1]]
 if args.more:
  args.at=sorted(set(args.at).union([447,454,519,522,526,531,552,573,949,1053,1249,1313,1377]))
 done=[check(args.folder,i,args.folder=='G',args.force) for i in args.at]
 if args.final:
  cut=rolls()[1]
  expected={i for i in range(2,1441) if cut[i]!=cut[i-1]}
  assert expected=={96,144,216,232,382,432,433,505,506,517,848,1153}
  assert expected.issubset(args.at)
  assert all(done)
