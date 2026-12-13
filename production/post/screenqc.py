"""Check every decoded frame against the corresponding 16-bit print.
Native luma and chroma all decoded, verified for uniqueness and range. Co-sited
960x540 averages for temporal and source identity, plus motion diagnostics.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from transfer import *
from pathlib import Path
import numpy as np, cv2, collections, time, math
from cues import pieces
cv2.setNumThreads(2)
def snap(item,px,frame):
 # Unpack Rec.709 Y'CbCr at left siting for the photographic checks.
 y,cb,cr=px
 h,w=y.shape
 yf=(np.float32(y)-16.)/219.
 xx=np.arange(w,dtype=np.float32)[None,:]*.5
 yy=(np.arange(h,dtype=np.float32)[:,None]-.5)*.5
 lift=lambda c: (cv2.remap(np.float32(c),np.broadcast_to(xx,(h,w)),np.broadcast_to(yy,(h,w)),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)-128.)/224.
 cf0,cf1=lift(cb),lift(cr)
 b=yf+1.8556*cf0
 r=yf+1.5748*cf1
 g=(yf-.2126*r-.0722*b)/.7152
 bgr=np.uint8(np.clip(cv2.merge([b,g,r])*255.+.5,0.,255.))
 if not item.is_dir():item.mkdir(parents=True,exist_ok=True)
 dest=item/('%04d.png'%frame)
 assert cv2.imwrite(str(dest),bgr,[cv2.IMWRITE_PNG_COMPRESSION,1])
def shot(a):
 q=np.float32(cv2.resize(a,(960,540),interpolation=cv2.INTER_AREA))
 return q
def reference(file):
 # Use area resampling on each 16-bit component independently.
 dims=(3,720,1280) if file.parent.name in ('R','RX','RT') else (3,2160,3840)
 pix=np.memmap(file,mode='r',dtype='<u2',shape=dims)
 g,b,r=[shot(p)/65535. for p in pix]
 y=.2126*r+.7152*g+.0722*b
 return (y*219.+16.,(b-y)*(224./1.8556)+128.,(r-y)*(224./1.5748)+128.)
def mov(d,prev,cur):
 # Estimate motion and the residual after moving the previous image forward.
 dis=cv2.DISOpticalFlow_create(1)
 small=lambda a:np.uint8(np.clip(a+.5,0.,255.))
 flow=dis.calc(small(cur),small(prev),None)
 h,w=prev.shape
 u,v=cv2.split(flow)
 mag=cv2.magnitude(u,v)
 u+=np.arange(w,dtype=np.float32)[None,:]
 v+=np.arange(h,dtype=np.float32)[:,None]
 a=cv2.remap(prev,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
 residual=cv2.absdiff(cur,a)
 med,p90=np.percentile(mag[::4,::4],[50,90])
 d.update(dis_median=float(med*4.),dis_p90=float(p90*4.),motion=float(residual.mean()),motion_p98=float(np.percentile(residual[::2,::2],98)),move_max=peakblock(residual))
def peakblock(err):
 cell=cv2.resize(err,(32,18),interpolation=cv2.INTER_AREA)
 lo,hi,il,ih=cv2.minMaxLoc(cell)
 return [round(float(hi),3),ih[0],ih[1]]
def reports(rows):
 arr=lambda k:np.array([r.get(k,np.nan) for r in rows],np.float64)
 fps=lambda idx:rows[idx]['frame']
 print('Statistics in video code values • min / mean / max • frame of max')
 out={}
 for k in ['y','contrast','shadow','light','subrange','superrange','clip','mean_error','rms_error','block_error','chroma_rms','bias','abs_delta','motion','motion_p98','dis_median','dis_p90','flicker']:
  if not any(k in r for r in rows):continue
  vals=arr(k);i=np.nanargmax(vals);low=np.nanargmin(vals)
  a,b,c=np.nanmin(vals),np.nanmean(vals),np.nanmax(vals)
  print('%-16s %8.4f   %8.4f   %8.4f     %4d'%(k,a,b,c,fps(i)))
  out[k]=dict(low=float(a),mean=float(b),high=float(c),frame=fps(i),minframe=fps(low))
 return out
def screen(p,seg,marks=(),motion=True):
 md=meta(p)
 V=next(s for s in md['streams'] if s['codec_type']=='video')
 w,h=V['width'],V['height']
 assert w in (3840,1920,1280) and h==w*9//16
 assert int(V['nb_frames'])==seg.length and V['avg_frame_rate']=='24/1' and V['pix_fmt']=='yuv420p'
 cmd=['ffmpeg','-nostdin','-nostats','-xerror','-loglevel','error','-threads','5','-i',str(p),'-map','0:v:0','-an','-fps_mode','passthrough','-c:v','rawvideo','-threads','1','-pix_fmt','yuv420p','-f','rawvideo','pipe:1']
 seg.precheck()
 checks=set()
 prev=None;rows=[];t=time.monotonic();log=ROOT/'logs'/(p.stem+'-decode.json')
 print(p.name,w,h,seg.start,seg.end,'verify source',seg.folder,'motion',motion,flush=True)
 with sp.Popen(cmd,stdout=sp.PIPE,stderr=None) as proc:
  try:
   for i,j in enumerate(seg.fs):
    data=proc.stdout.read(w*h*3//2)
    assert len(data)==w*h*3//2,'truncated %d'%j
    crc=hashlib.sha256(data).hexdigest()
    assert crc not in checks,'decoded frame repeated %d'%j
    checks.add(crc)
    packed=np.frombuffer(data,dtype=np.uint8)
    luma=packed[:w*h].reshape(h,w)
    cb,cr=packed[w*h:].reshape(2,h//2,w//2)
    if j in marks:snap(ROOT/'previews'/('decode-'+p.stem),(luma,cb,cr),j)
    y,u,v=[shot(q) for q in [luma,cb,cr]]
    ry,ru,rv=reference(seg.frame(j))
    err=y-ry
    rms=float(np.sqrt(np.mean(np.square(err))))
    cerr=float(np.sqrt(.5*(np.mean(np.square(u-ru))+np.mean(np.square(v-rv)))))
    worst=peakblock(abs(err))
    dark,bright=np.percentile(y[::2,::2],[.1,99.9])
    hist=cv2.calcHist([luma],[0],None,[256],[0,256]).ravel()
    d=dict(frame=j,sha256=crc,y=float(y.mean()),contrast=float(y.std()),shadow=float(dark),light=float(bright),
       subrange=float(hist[:16].sum()/(w*h)*100),superrange=float(hist[236:].sum()/(w*h)*100),clip=int(hist[0]+hist[255]),
       rms_error=rms,mean_error=float(np.mean(abs(err))),block_error=worst[0],bias=float(np.mean(err)),chroma_rms=cerr,err_cell=worst[1:])
    if prev is not None:
     d.update(abs_delta=float(cv2.absdiff(prev,y).mean()),delta=float(y.mean()-prev.mean()),prior_error=float(np.sqrt(np.mean(np.square(y-last_ref)))))
     rows[-1].update(next_error=float(np.sqrt(np.mean(np.square(prev-ry)))))
     if motion:mov(d,prev,y)
     if len(rows)>=2:rows[-1].update(flicker=abs(d['delta']-rows[-1]['delta'])*.5)
    prev=y;last_ref=ry
    rows.append(d)
    if (i+1)%120==0 or i+1==seg.length:print('Checked',j,'%.1f s'%(time.monotonic()-t),flush=True)
   assert proc.stdout.read(1)==b'','extra frames found'
   assert proc.wait()==0
  finally:
   if proc.poll() is None:proc.terminate()
 print(len(checks),'different frames, no decoder errors')
 result=reports(rows)
 failures=[]
 for d in rows:
  for key in ('prior_error','next_error'):
   if d.get(key,1e6)<=d['rms_error']:failures.append((d['frame'],key))
  if d['clip']>30 or d['y']<23 or d['contrast']<3:failures.append((d['frame'],'extreme values'))
  if d['rms_error']>2.96 or d['block_error']>7.9:failures.append((d['frame'],'transfer'))
  if d.get('abs_delta',2.)<.013:failures.append((d['frame'],'motion'))
 log.write_text(json.dumps(dict(name=p.name,dimensions=[w,h],count=len(rows),folder=seg.folder,summary=result,failures=failures,frames=rows),indent=1,ensure_ascii=False)+'\n')
 assert not failures,failures[:10]
 print('Every exposure closest to intended source, no missing or duplicated frames',flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('path',type=Path)
 ap.add_argument('-s',type=int,default=1)
 ap.add_argument('-e',type=int,default=1440)
 ap.add_argument('-f',type=str,default='G')
 ap.add_argument('--overrides',default='')
 ap.add_argument('--snap',type=str,default='')
 ap.add_argument('--fast',action='store_true')
 a=ap.parse_args()
 marks=[int(v) for v in a.snap.split(',') if v]
 n=Segment(a.s,a.e,a.f,a.overrides)
 screen(a.path,n,marks,not a.fast)
