"""Check hvc1 interoperability, decoded frame timing, color values, and identify every image."""
from telecine import *
from arclight import linear,ly,p3,screen,write,resize
import numpy as np,cv2,struct,sys,os
def config(path,cll,frames):
 # Verify out-of-band parameter sets and HDR description in the HEVC configuration record.
 with path.open('rb') as fp:header=fp.read(1<<20)
 assert header.find(b'colrnclx'+struct.pack('>HHHB',9,16,9,0))>0
 offset=header.index(b'hvcC')
 a=offset+4
 assert (header[a+21]&3)==3
 num=header[a+22];a+=23
 arrangements=set()
 hdrdata=[]
 for t in range(num):
  code,size=struct.unpack_from('>BH',header,a);a+=3
  code0=code&63
  if code0 in [32,33,34]:
   arrangements.add(code0)
   assert code&128
  for j in range(size):
   n=struct.unpack_from('>H',header,a)[0];a+=2
   b=header[a:a+n];a+=n
   if code0==39 and b[2] in (137,144):
    clean=b[4:].replace(b'\x00\x00\x03',b'\x00\x00')
    sz=b[3]
    assert len(clean)>=sz
    hdrdata.append((b[2],clean[:sz]))
 assert arrangements=={32,33,34}
 assert a==offset-4+struct.unpack_from('>I',header,offset-4)[0]
 extra=dict(hdrdata)
 assert struct.unpack('>HH',extra[144])==cll
 assert struct.unpack('>8H2I',extra[137])==(13250,34500,7500,3000,34000,16000,15635,16450,10000000,5)
 packets=json.loads(sp.check_output(PROBE+['-select_streams','v:0','-show_packets','-show_entries','packet=pos,size,pts,flags','-of','json',str(path)]))['packets']
 assert len(packets)==frames
 cnt=0;nkeys=0
 with path.open('rb') as fp:
  for pkt in packets:
   a=int(pkt['pos']);end=a+int(pkt['size'])
   fp.seek(a);raw=fp.read(end-a)
   i=0; units=[]
   while i+4<len(raw):
    size=struct.unpack_from('>I',raw,i)[0]
    assert 2<=size<=len(raw)-i-4
    units.append((raw[i+4]>>1)&63)
    i+=4+size
   assert i==len(raw) and not set(units).intersection([32,33,34])
   assert any(n<32 for n in units)
   if 'K' in pkt['flags']:
    assert 39 in units
    nkeys+=1
   cnt+=len(units)
 print('Checked video sample description and',cnt,'units in',len(packets),'samples,',nkeys,'independent pictures with HDR metadata.',flush=True)
def reduce(a):return cv2.resize(a,(960,540),interpolation=cv2.INTER_AREA).astype(np.float32)
def pqimage(y,cb,cr):
 # Chroma samples at x=0,2,4,..., y=.5,2.5,4.5,... . Always upsample before the display transfer.
 def chroma(x):
  uv=np.float32([[.5,0,0.],[0.,.5,-.25]])
  v=cv2.warpAffine(np.float32(x),uv,(3840,2160),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
  return (v-512.)/896.
 t=(np.float32(y)-64.)/876.
 r=t+1.4746*chroma(cr);b=t+1.8814*chroma(cb)
 g=(t-.2627*r-.0593*b)/.678
 return np.clip(cv2.merge([r,g,b]),0.,1.)
def snapshots(exposure,src,n,dst):
 dst.mkdir(exist_ok=True,parents=True)
 displays=linear(exposure)
 y=ly(displays)
 px=screen(displays)
 write(dst/f'{n:04d}.jpg',resize(px,1600),q=98)
 write(dst/f'{n:04d}-headroom.jpg',resize(screen(displays,effective=1000.,knee=.87),1280),q=96)
 g,b,r=src
 ref=cv2.merge([r,g,b]).astype('f')*(1./65535.)
 d=(exposure-ref)*876.
 yref=ly(linear(ref))
 diffuse=(yref>1.)&(yref<100.)
 lit=yref>203.
 return dict(peakY=float(y.max()),meanY=float(y.mean()),rgbRPQ=float(np.sqrt((d*d).mean())),y_ae=float(abs(y-yref).mean()),diffuse_y_rel_mae=float(abs(y[diffuse]/yref[diffuse]-1.).mean()),light_y_rel_mae=float(abs(y[lit]/yref[lit]-1.).mean()) if lit.any() else 0.,lit_count=int(lit.sum()),yref=float(yref.mean()))
def decode(file,seg,grab):
 print(file.name,'checks',len(seg.fs),'at 3840 x 2160',flush=True)
 seg.precheck();cll=maxes(seg)
 inspect(file,seg,cll)
 config(file,cll,seg.length)
 dst=ROOT/'previews'/('decode-'+file.stem)
 cmd=['ffmpeg','-nostdin','-nostats','-xerror','-loglevel','error','-threads','5','-i',str(file),'-map','0:v:0','-an','-fps_mode','passthrough','-c:v','rawvideo','-pix_fmt','yuv420p10le','-threads','1','-f','rawvideo','pipe:1']
 prev=None;data=[];hashes=set();n=3840*2160;start=time.monotonic()
 rms=lambda x:float(np.sqrt(np.mean(x*x)))
 with sp.Popen(cmd,stdout=sp.PIPE) as proc:
  try:
   for j,f in enumerate(seg.fs):
    b=proc.stdout.read(n*3)
    assert len(b)==n*3
    crc=hashlib.sha256(b).hexdigest();assert crc not in hashes
    hashes.add(crc)
    dat=np.frombuffer(b,dtype='<u2')
    y=dat[:n].reshape(2160,3840);u,v=dat[n:].reshape(2,1080,1920)
    gbr=np.memmap(seg.frame(f),dtype='<u2',mode='r',shape=(3,2160,3840))
    g,bl,r=[reduce(x)/65535. for x in gbr]
    ry=.2627*r+.678*g+.0593*bl
    ru=(bl-ry)*(896./1.8814)+512.;rv=(r-ry)*(896./1.4746)+512.
    ry=ry*876.+64.
    yy=reduce(y);uu=reduce(u);vv=reduce(v)
    d=yy-ry
    md=dict(frame=f,crc=crc,ymin=int(y.min()),ymax=int(y.max()),mean=float(yy.mean()),sd=float(yy.std()),rms_y=rms(d),rms_cb=rms(uu-ru),rms_cr=rms(vv-rv),bias=float(d.mean()),block=float(cv2.resize(abs(d),(48,27),interpolation=cv2.INTER_AREA).max()))
    if prev is not None:
     md['prior']=rms(yy-py)
     prev['next']=rms(y0-ry)
    if f in grab:
     md['meter']=snapshots(pqimage(y,u,v),gbr,f,dst)
    prev=md;py=ry;y0=yy;data.append(md)
    if (j+1)%120==0 or j+1==len(seg.fs):print('Frame',f,'through decoder',round(time.monotonic()-start,1),'s',flush=True)
   assert proc.stdout.read(1)==b''
   assert proc.wait()==0
  finally:
   if proc.poll() is None:proc.terminate()
 flags=[]
 for row in data:
  if row['rms_y']>=min(row.get('next',100.),row.get('prior',100.)):flags.append((row['frame'],'ordering'))
  if row['ymin']==0 or row['ymax']>895 or row['sd']<4.:flags.append((row['frame'],'range'))
  if row['rms_y']>8. or abs(row['bias'])>1.2 or row['block']>19.:flags.append((row['frame'],'difference'))
 for k in ['ymin','ymax','mean','sd','rms_y','rms_cb','rms_cr','bias','block']:
  vals=np.float64([row[k] for row in data]);low,idx=vals.argmin(),vals.argmax()
  print('%8s %8.4f–%8.4f avg %8.4f   %04d %04d'%(k,vals[low],vals[idx],vals.mean(),data[low]['frame'],data[idx]['frame']),flush=True)
 (ROOT/'logs'/(file.stem+'-decode.json')).write_text(json.dumps(dict(frames=data,flags=flags),indent=1)+'\n')
 assert not flags,flags[:8]
 print('Verified',len(hashes),'unique exposures. Headers, timing and pixel checks passed.')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('path',type=Path)
 p.add_argument('-s',type=int,default=1);p.add_argument('-e',type=int,default=1440);p.add_argument('--snap',default='')
 a=p.parse_args()
 decode(a.path,Segment(a.s,a.e,'H'),list(map(int,a.snap.split(','))) if a.snap else [])
