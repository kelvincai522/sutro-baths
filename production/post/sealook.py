from lookdev import *
def toe(v,a=.070,b=.008):
 # Join the linear midtones C1 to an exponential toe.
 r=a-b
 return np.where(v<a,b+r*np.exp(np.minimum(v-a,0.)/r),v)
def shoulder(v,a=.896,b=.999):
 r=b-a
 return np.where(v>a,b-r*np.exp(np.minimum(a-v,0.)/r),v)
def primary(a,bloom=1.19,vign=.367,cyan=.51,crisp=.061,sat=.082,ev=.377,micro=.11,depth=0.):
 h,w=a.shape[:2]
 f=w/3840
 x=scatter(a,amt=bloom*(1.+.24*depth)) if bloom else a.copy()
 radius=field(h,w)
 lum=luma(x)
 k=1./(1.+lum*10.)
 x[:,:,0]*=1.+cyan*(.041-.12*k)
 x[:,:,1]*=1.+cyan*(.002+.015*k)
 x[:,:,2]*=1.+cyan*(-.036+.096*k)+depth*.077
 lum=luma(x)
 # Modulate saturation by channel headroom. Retain the subtle reds of submerged costume and skin.
 ratio=np.minimum(np.minimum(x[:,:,0],x[:,:,1]),x[:,:,2])/(.00001+lum)
 safesat=sat*adapt(ratio/.43)
 x+=(x-lum[:,:,None])*safesat[:,:,None]
 powers=ev-.24-vign*radius**2.19+.231*depth
 if crisp:
  ld=np.log2(.0131+lum)
  down=resize(ld,min(560,w))
  medium=cv2.resize(cv2.GaussianBlur(down,(0,0),10.44),(w,h),interpolation=cv2.INTER_CUBIC)
  detail=cv2.GaussianBlur(ld,(0,0),max(1.43,5*f))-medium
  powers+=crisp*np.tanh(detail*1.28)
 if micro:
  z=np.log2(lum+.0094)
  d=z-cv2.GaussianBlur(z,(0,0),1.46*f+.096)
  powers+=np.clip(d,-.718,.718)*micro
 x*=np.exp2(powers)[:,:,None]
 return np.maximum(x,0.)
def printfilm(y,film=1.,sat=.042,depth=0.):
 v=luma(y)
 lo=np.min(y,2)
 k=(1-adapt(v/.861))*adapt((lo+.022)/.257)
 y+=sat*k[:,:,None]*(y-v[:,:,None])
 s=np.maximum(0,np.sin(v*np.pi))
 r=film*.0134*np.sin(np.pi*2.107*v)*s**1.053
 y-=r[:,:,None]
 # Shaded bleachers, warm windows and lanterns must retain their hue.
 return shoulder(toe(y,.0471,.012),.942,.9995)
def process(x,frame,version='D'):
 depth=adapt((frame-437.)/18.)*adapt((538.-frame)/17.)
 if version in ('N','J','T'):
  from wetplate import exposure
  return exposure(x,frame,version)
 if version=='D':return printfilm(colored(primary(x,depth=depth)),depth=depth)
 if version=='E':return printfilm(colored(primary(x,bloom=1.724,vign=.432,cyan=.757,crisp=.091,sat=.151,ev=.46,micro=.173,depth=depth)),film=1.3,sat=.059,depth=depth)
 if version=='F':return printfilm(colored(primary(x,bloom=1.442,vign=.413,cyan=.831,crisp=.086,sat=.137,ev=.415,micro=.157,depth=depth)),film=1.187,sat=.043,depth=depth)
 return colored(x)
def proof(file,w=1600,versions='ADE'):
 arr=read(file);f=int(Path(file).stem)
 if w<3840:arr=resize(arr,w)
 dest=ROOT/'previews'/'looks'
 for c in versions:
  t=time.perf_counter();result=process(arr,f,c)
  print(f,c,round(time.perf_counter()-t,3),np.round(result.mean((0,1)),3),np.percentile(result[::11],[.01,.1,2,99.9,99.99]).round(3),flush=True)
  write(dest/('%04d%s.jpg'%(f,c)),result,98)
if __name__=='__main__':
 for s in sys.argv[3:]:proof(s,int(sys.argv[1]),sys.argv[2])
