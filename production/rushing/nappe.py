"""Build the two optically independent fields for Blender. Each texel stores
the offset of a sample from its rest point or its velocity per film frame.
The fourth channel is the air or visibility fraction.
"""
from crest import *
import OpenEXR,json,hashlib
F0=654;TILES=(16,8);N=TILES[0]*TILES[1];FACEWIDTH=384
def grids(rows,cols,reps,base):
 u=np.arange(rows*cols*reps).reshape(reps,rows,cols)[:,:-1,:-1].ravel()+base
 return np.column_stack((u,u+cols,u+cols+1,u+1))
def geometry(ch,detail):
 bed=ch.rest.reshape(-1,3)
 fall=ch.fallplane.reshape(-1,3)
 sizes=np.r_[np.zeros(NS*NY+NSTEP*WIDTH*SPOUT+2*NH*NC),detail.spray(710.)[3],detail.ice(710.)[3]]
 origin=np.array([plate.length-.016,0.,.189])
 secondary=origin*np.ones((len(sizes)-len(bed)-len(fall),3))
 rest=np.concatenate([bed,fall,secondary])
 pos=plate.project(rest)
 a=grids(NS,NY,1,0)
 b=grids(NSTEP,WIDTH,SPOUT,len(bed))
 c=grids(NH,NC,2,len(bed)+len(fall))
 faces=np.concatenate([a,b,c])
 materials=np.r_[np.zeros(len(a)),np.ones(len(b)),np.full(len(c),2)]
 return rest,dict(pos=pos.astype('f'),radius=sizes.astype('f'),quad=faces.astype('i'),slot=materials.astype('i'))
def assemble(ch,detail,f):
 strata=[ch.plate(f),ch.fall(f),detail.crest(f),detail.spray(f),detail.ice(f)]
 q=np.concatenate([e[0].reshape(-1,3) for e in strata])
 a=np.concatenate([e[1].ravel() for e in strata])
 w=np.concatenate([e[2].ravel() for e in strata])
 return q,a,w
def aperture(f):
 return ease(f,655.6,666.3)*ease(f,777.4,756.8)
def store(dest,proxy=False):
 p=HERE/'cache'/dest
 path=p/'packed';path.mkdir(exist_ok=True)
 start=time.time()
 ch=Channel(p)
 detail=Bow(ch,proxy)
 rest,geo=geometry(ch,detail)
 np.savez(path/'domain.npz',**geo)
 w=FACEWIDTH;h=(len(rest)+w-1)//w
 m=np.zeros((2,h*TILES[1],w*TILES[0],4),'e')
 m[:,:,:,3]=.25
 indices=(653,656,660,665,666,670,683,695,711,716,718,719,720,721,722,723,724,726,729,744,758,767,774,777)
 limit=.164
 error=0
 for it in range(N):
  f=F0+it
  fy,fx=divmod(it,TILES[0])
  q0,a0,w0=assemble(ch,detail,f)
  prem=assemble(ch,detail,f-limit)
  post=assemble(ch,detail,f+limit)
  dq=(q0-rest)@plate.rotation
  dv=(post[0]-prem[0])@plate.rotation/(2.*limit)
  # The two sub-exposures must refer to one release time. Clear
  # discontinuities at birth, collision, wrap and re-use of the seeds.
  i=len(rest)-SECONDARY-MIST
  delta=norm((post[0]+prem[0])*.5-q0)
  bad=(delta[i:]>.019)|(norm(dv[i:])>.65)
  dv[i:][bad]=0.
  w0[i:][bad]=0.
  # Limit a path that crosses the end of a fragmented ribbon.
  speed=norm(dv)
  dv*=np.minimum(1.,.48/np.maximum(speed,1.e-6))[:,None]
  weight=w0*aperture(f)
  assert np.isfinite(dq).all() and np.isfinite(dv).all()
  assert min(a0.min(),w0.min())>=0. and max(a0.max(),w0.max())<=1.001
  q=np.zeros((2,w*h,4),'e')
  q[:,:,3]=.25
  q[0,:len(rest),:3]=dq
  q[1,:len(rest),:3]=dv
  q[0,:len(rest),3]=a0+.25
  q[1,:len(rest),3]=weight+.25
  # Float16 is storing offsets, not the stage coordinates. Check the
  # position error on both the brass and its near-lip discharge.
  dec=q[0,:len(rest),:3].astype('d')
  err=norm(dec-dq)
  error=max(error,err[:NS*NY+SPOUT*NSTEP*WIDTH].max())
  m[:,fy*h:(fy+1)*h,fx*w:(fx+1)*w]=q.reshape(2,h,w,4)
  if f in indices:
   np.savez(path/('exposure%04d.npz'%(f+OFFSET)),v=dec+geo['pos'],vel=q[1,:len(rest),:3].astype('d'),w=q[1,:len(rest),3].astype('d')-.25,a=q[0,:len(rest),3].astype('d')-.25)
   print(f+OFFSET,'visibility %.4f' % aperture(f),'active',int(np.sum(weight>.01)),'drops',int(np.sum(weight[i:]>.01)),
     'high speed',round(np.quantile(speed,.998)*24.,3),'m/s',round(time.time()-start,1),flush=True)
 print('Max error on plate and nappe',round(1e3*error,4),'mm')
 assert error<.0011
 info={'start':F0+OFFSET,'count':N,'grid':TILES,'nx':w,'ny':h,'first_drop':len(rest)-MIST-SECONDARY,'count_points':len(rest),'files':[]}
 for k,name in enumerate((TITLE+' • arc and foam',TITLE+' • motion and depth')):
  target=path/(name+'.exr')
  rgba=np.ascontiguousarray(m[k,::-1])
  header={'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage,'framesFrom':F0+OFFSET}
  with OpenEXR.File(header,{'RGBA':rgba}) as z:z.write(str(target))
  with OpenEXR.File(str(target)) as z:assert np.array_equal(rgba,z.channels()['RGBA'].pixels)
  data=target.read_bytes()
  info['files'].append(dict(file=target.name,size=len(data),sha256=hashlib.sha256(data).hexdigest()))
  print('Packed',name,len(data),'bytes')
 (path/'layout.json').write_text(json.dumps(info,indent=2))
 print('Done',round(time.time()-start,2),'s.')
if __name__=='__main__': store(sys.argv[1],'proxy' in sys.argv)
