"""Check the belt against the shirt and ease it across the waist."""
import sys
sys.dont_write_bytecode=True
from stage import Study,_norm,_dot,_unit,_ramp,_pulse,_arc,np,out,njit
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from intersect import count

def parts(a):
 t=a.t[(a.m>=6)&(a.m<=9)]
 e=np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]))
 adjacency=coo_matrix((np.ones(len(e)),e.T),shape=(len(a.v),)*2)
 _,labels=connected_components(adjacency,directed=False)
 return np.bincount(labels)[labels]
def source():
 a=Study('base',601);what=parts(a)
 main=what==6326
 waist=np.isin(what,[1576,326,248])&(a.v[:,2]>-.123)
 ids=np.flatnonzero(waist)
 body=a.t[main[a.t].all(1)]
 body=body[(a.v[body,2].max(1)>-.215)&(a.v[body,2].min(1)<.23)]
 trim=a.t[waist[a.t].all(1)]
 assert len(ids)==1464
 return a,what,ids,body,trim

@njit(cache=True)
def gap(v,body,xyz):
 n=len(xyz)
 result=np.empty(n)
 for m in range(n):
  x,y,z=xyz[m]
  cy=-(z-.1)*.172-.024
  y-=cy
  rho=(x*x+y*y)**.5
  x/=rho;y/=rho
  deepest=-1.
  for i in range(len(body)):
   a,b,c=body[i]
   az=v[a,2]-z;bz=v[b,2]-z;cz=v[c,2]-z
   if (az>0 and bz>0 and cz>0) or (az<0 and bz<0 and cz<0):continue
   ax=v[a,0];ay=v[a,1]-cy
   bx=v[b,0];by=v[b,1]-cy
   cx=v[c,0];ccy=v[c,1]-cy
   ah=ax*y-ay*x;bh=bx*y-by*x;ch=cx*y-ccy*x
   if (ah>0 and bh>0 and ch>0) or (ah<0 and bh<0 and ch<0):continue
   p=bz*ch-cz*bh;q=cz*ah-az*ch;r=az*bh-bz*ah
   w=p+q+r
   if abs(w)<1.e-14:continue
   if (p*w<0) or (q*w<0) or (r*w<0):continue
   reach=((p*ax+q*bx+r*cx)*x+(p*ay+q*by+r*ccy)*y)/w
   deepest=max(deepest,reach)
  result[m]=rho-deepest
 return result

def draft(v):
 x,y,z=v.T
 cy=-(z-.1)*.172-.024
 g=_ramp(z,-.123,.124)
 dy=np.where(y<cy,.0125,.022)
 return -np.c_[x/.19*.022,(y-cy)/.154*dy,np.zeros_like(z)]*g[:,None]

def report(a,what,ids,body,v,d):
 xyz=v[ids]+d
 s=gap(v,body,xyz)
 x,y,z=xyz.T
 cy=-(z-.1)*.172-.024
 deg=np.rad2deg(np.arctan2(y-cy,x))
 for code in (1576,326,248):
  sel=what[ids]==code
  print(code,'range mm',np.round(1000.*np.percentile(s[sel],[0,1,50,99,100]),2))
  rr=[]
  for direction in range(-165,180,30):
   k=sel&(abs(deg-direction)<=15.)&(z>.068)
   if not np.any(k):continue
   rr.append([direction,*np.percentile(1000.*s[k],[0,50,100])])
  print(np.array(rr).round(1))

if __name__=='__main__':
 a,what,ids,body,t=source()
 v=a.v.astype(float)
 print(len(v),len(ids),len(body),len(t))
 print('As cut')
 report(a,what,ids,body,v,np.zeros((len(ids),3)))
 print('After')
 report(a,what,ids,body,v,draft(v[ids]))

def inverse(a,n):
 M=a.D[n,1]
 return (a.posed[n].astype(float)-M[:3,3])@M[:3,:3]

def fit(tag='fitted'):
 a,what,ids,t,trim=source()
 x=Study(tag,601)
 v=a.v.astype(float)
 d=v[ids]
 checks=[147,151,157,165,172,177,181,186,190,193,197,199,200,201,203,206,210,212]
 minima=[gap(v,t,d)]
 for f in checks:
  shape=inverse(x,x.index(f))
  minima.append(gap(shape,t,shape[ids]))
 raw=np.min(minima,axis=0)
 print('raw min clearance',raw.min()*1.e3,flush=True)
 # The narrow belt and trims share a single, smooth inward motion.
 # Limit the easing by the closest layer in any of the posed tests.
 X,Y,Z=d.T
 cy=-(Z-.1)*.172-.024
 uv=_unit(np.c_[X,Y-cy])
 g=_ramp(Z,-.123,.114)*(1.+.26*_ramp(Z,.101,.142))
 limit=(raw-.0037)/np.maximum(g,.01)
 assert limit.min()>0.
 dirs=np.c_[uv*.17,Z*1.55]
 from scipy.spatial.distance import cdist
 bias=np.sqrt(cdist(dirs,dirs)**2+.004**2)-.004
 field=(limit[None,:]+.25*bias).min(1)
 shift=-np.c_[uv,np.zeros_like(X)]*(np.minimum(field,.023)*g)[:,None]
 print('ease max',_norm(shift).max()*1.e3,flush=True)
 for code in (1576,326,248):
  focus=(what[ids]==code)&(Z>.077)
  print('Gap',code,'before mm',np.round(np.percentile(raw[focus],[0,5,50,95,100])*1000.,1),'after',np.round(np.percentile(raw[focus]-_norm(shift[focus]),[0,5,50,95,100])*1.e3,1))
 np.savez(out/'waist.npz',ids=ids,shift=shift)

def lift(p):
 data=np.load(out/'waist.npz')
 g=_arc(p.f,145.,156.,205.,214.)
 return data['ids'],data['shift'][None]*g[:,None,None]

def test(a):
 base,what,ids,t,trim=source()
 v=base.v.astype(float)
 top=(v[ids,2]>.075)
 findings=[]
 faces=np.vstack((t,trim))
 cat=np.r_[np.zeros(len(t)),np.ones(len(trim))].astype(int)
 test=np.array([[False,True],[True,False]],bool)
 for i,f in enumerate(a.time):
  y=inverse(a,i)
  d=gap(y,t,y[ids])
  crossed=len(count(y,faces,cat,test))
  findings.append([f,d.min()*1.e3,np.median(d[top])*1.e3,d[top].max()*1.e3,crossed])
 r=np.array(findings)
 print('Minimum gaps',r[r[:,1].argmin()],'Max crossing',r[r[:,4].argmax()])
 print('plateau',r[(r[:,0]>=156)&(r[:,0]<=205),1:4].mean(0))
 return r
