"""Prepare a traceable 16-bit PQ sequence, independently of the SDR video encode."""
from prism import *
from transfer import verify
def report(pqr,meta):
 q=linear(pqr)
 p=p3(q)
 t=ly(q)
 # HDR10 content luminance is measured as maximum RGB in linear BT.2020 before chroma subsampling.
 maxrgb=q.max(axis=2)
 bracket=np.array([.01,.1,1.,10.,25.,50.,100.,203.,400.,600.,800.,950.])
 qs=np.percentile(t[::3],[.1,1.,10.,50.,90.,99.,99.9,99.99])
 samples=np.cumsum(np.histogram(t[::3],bins=np.r_[-1.,bracket,2000.])[0])
 meta.update(P3min=float(p.min()),P3max=float(p.max()),cll=float(maxrgb.max()),fall=float(maxrgb.mean(dtype='d')),ymax=float(t.max()),yav=float(t.mean(dtype='d')),black=float(t.min()),qspq=qs.round(4).tolist(),histogram=(samples*1./samples[-1]).round(7).tolist(),over=float((t>203.).mean()))
 if meta['P3min']<-.14 or meta['P3max']>1001.:
  raise ValueError('Unexpected HDR gamut '+str(meta))
 return screen(resize(q,1280))
def expose(f,tag='H',again=False):
 start=time.perf_counter()
 out=grade_path(f,tag)
 prev=ROOT/'previews'/('view'+tag)/('%04d.jpg'%f)
 src=grade_path(f,'G');head=src.with_suffix('.json')
 if not head.exists() or not src.exists():return 0
 m=out.with_suffix('.json')
 digest=json.loads(head.read_text())['crc']
 if not again and m.exists() and out.exists() and prev.exists() and json.loads(m.read_text())['before_hash']==digest:return -1
 prev.parent.mkdir(parents=True,exist_ok=True)
 out.parent.mkdir(parents=True,exist_ok=True)
 q,r=build(f,1.06)
 assert q.shape==(2160,3840,3)
 assert q.min()>=0. and q.max()<=.7520
 v=np.empty((3,2160,3840),dtype='<u2')
 for i,j in enumerate((1,2,0)):
  v[i]=np.clip(q[...,j]*65535.+.5,0.,65535.)
 r.update(eotf='PQ',primaries='Rec.2020',master='1000 nit P3-D65',weight=1.06)
 p=report(q,r)
 r.update(crc=hashlib.sha256(v.data).hexdigest())
 tmp=out.with_name('.'+out.name)
 with tmp.open('wb') as fh:fh.write(v.data)
 assert tmp.stat().st_size==v.nbytes==3840*2160*6
 tmp.replace(out)
 jpg=prev.with_name('.'+prev.name)
 write(jpg,p,q=96)
 jpg.replace(prev)
 r.update(seconds=elapsed(start),done=datetime.now(timezone.utc).isoformat(timespec='seconds'))
 tmp=m.with_name('.'+m.name)
 tmp.write_text(json.dumps(r,indent=1)+'\n')
 tmp.replace(m)
 print('PQ',tag,f,r['seconds'],'s. Peak %.1f FALL %.2f Y avg %.2f P3 [%.3f, %.3f]'%(r['cll'],r['fall'],r['yav'],r['P3min'],r['P3max']),flush=True)
 return 1
def generate():
 t0=time.perf_counter()
 ap=argparse.ArgumentParser()
 ap.add_argument('first',type=int,nargs='?',default=1)
 ap.add_argument('last',type=int,nargs='?',default=1440)
 ap.add_argument('--tag',default='H',choices=['H','HP'])
 ap.add_argument('--files',default='')
 ap.add_argument('--again',action='store_true')
 a=ap.parse_args()
 fs=range(a.first,a.last+1) if not a.files else list(map(int,a.files.split(',')))
 n=0
 for f in fs:
  if (ROOT/'logs'/('grade'+a.tag+'.stop')).exists():break
  v=expose(f,a.tag,a.again)
  if v==0:break
  if v>0:n+=1
 print('Created',n,'frames in',elapsed(t0),'seconds',flush=True)
if __name__=='__main__':generate()
