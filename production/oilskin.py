"""A gathered bathing cap with a striped silk binding. Pleats, brim and draw
tapes are formed in the design coordinates of the performer's actual hair."""
import numpy as np
from math import pi,cos,sin
from filigree import indices,normal
from scipy.interpolate import PchipInterpolator
def bonnet(a):
 org=a.origin;s=a.scale;wh='Head'
 t=np.linspace(0.,2.*pi,156,endpoint=False)
 u,v=np.sin(t),-np.cos(t)
 # Relative to the top of the head, including extra depth for the knot.
 ring=np.array([
 [0.,-.079,.084,.115,.012,.001], [.05,-.093,.096,.124,.013,.0015],
 [.094,-.094,.109,.131,.014,.001], [.116,-.09,.107,.132,.014,.0016],
 [.15,-.084,.106,.132,.015,.001], [.2,-.062,.109,.133,.016,.00126],
 [.24,-.059,.111,.133,.017,.0019],[.288,-.056,.116,.14,.017,.006],
 [.39,-.041,.126,.149,.016,.007], [.539,-.014,.128,.145,.019,.0071],
 [.69,.014,.109,.127,.017,.005],[.822,.039,.081,.096,.022,.00271],
 [.921,.049,.043,.062,.019,.00121], [.993,.052,.0035,.0044,.021,.0002],
 [1.,.052,.000011,.00002,.021,.0]])
 interp=PchipInterpolator(ring[:,0],ring[:,1:])
 def pos(b,dr=0.):
  z,rx,ry,cy,r=interp(b)
  q=t+.058*np.cos(4*t-.76)+.086*np.sin(2*t+1.12)+.109*b
  pleat=(.7*np.sin(18*q+.511*np.sin(7*b+t))+.515*np.cos(36*q+.78)+.283*np.sin(17*q-7*b))
  shape=np.sin(t*7+4.537*b)+.53*np.cos(4*t-b)
  df=r*(pleat+.33*shape)+dr
  # Back arches over the bun and pulls into the fastening below it.
  damp=(1.-b)**1.34
  z=z-(.018+.043*(v+1.)+.011*v*v)*damp + .0022*u*damp + r*.32*shape
  z+=(.041-.015*v)*damp
  z+=.0071*np.sin(t*3.+1.9*b)*r/.007
  z-=.0041*np.sin(t*7-3*b)*r/.007
  z-=.0091*b
  z+=.0073*np.sin(2*t)*np.sin(b*np.pi)
  # Pull the cap closer to the hairline at the temples.
  rx*=.943
  ry*=.949
  cy+=.0042*b
  df*=1.092
  return org+s*np.column_stack((u*(rx+df),cy+v*(ry+df),z))
 q=np.unique(np.r_[np.linspace(0.,1.,38),ring[:,0],[.125,.137,.146,.169,.2,.22,.225,.229]])
 p=np.vstack([pos(b) for b in q])
 m=[]
 for i,b in enumerate(q[:-1]):
  if .122<=b<.227:
   k='bandwhite' if .136<=b<.146 or .199<=b<.217 else 'indigo'
  elif .221<=b<.269:k='creamseam'
  else:k='oilcloth'
  m.extend([a.idx(k)]*len(t))
 a.add(p,indices(len(q),len(t)),wh,np.array(m))
 for b,c,r in [(.115,'indigo',.00197),(.216,'indigo',.00173),(.245,'bandwhite',.00174),(.634,'creamseam',.00082)]:
  v0=pos(b,.00035)
  a.strand(np.vstack((v0,v0[:1])),r,c,wh,5)
 # Small side knot gathered into a rosette, with a pair of folded draw tapes.
 center=pos(.165,.0035)[int(len(t)*.257)]
 for j in range(8):
  ang=j*pi/4
  f=np.linspace(0.,pi,14)
  col='indigo' if j%2 else 'bandwhite'
  U=np.array([0.,cos(ang),sin(ang)])
  V=np.array([0.,-sin(ang),cos(ang)])
  pts=center+s*(.0211*U*np.sin(f)[:,None]-.0079*V*np.sin(2*f)[:,None]+np.array([.0078,0.,.0])*np.sin(f)[:,None])
  a.strand(pts,.00453,col,wh,6)
 a.bead(center+[.012,0,0],(.0068,.0097,.0097),'indigo',n=16)
 a.bead(center+[.018,0,0],.00361,'creamseam')
 for j in (-1,1):
  vv=[]
  for u0 in np.linspace(0.,1.,14):
   for v0 in np.linspace(-1.,1.,6):
    xx=.0041+.003*np.sin(u0*3.248)-.00185*v0**2-.008*u0**2
    yy=v0*.009+.035*u0+j*.0214*u0
    zz=-.054*u0+.007*j*u0+.0044*v0*j
    vv.append(center+s*np.array([xx,yy,zz]))
  ff=[(k,k+1,k+7,k+6) for i in range(13) for k in range(i*6,i*6+5)]
  a.add(vv,ff,wh,'indigo')
  a.strand(np.array(vv)[::6],.00094,'bandwhite',wh,5)
def tucks(a):
 # Dress tucks, turnings and narrow parallel braid follow the deformed garment.
 from scipy.spatial import cKDTree
 from grooming import normals
 w=a.src['w']/255.;p=a.body;v0=p.copy()
 mats=[k for k in ('cloth','piping','logo') if k in a.original]
 f=a.faces0[np.isin(a.material,[a.original.index(k) for k in mats])]
 ix=np.unique(f)
 n=normals(p,f)
 delta=np.zeros_like(p)
 x=p[:,0];y=p[:,1];z=p[:,2]+a.meta['hip'][2]
 arm=w[:,7]+w[:,14];side=np.sign(x)
 def soften(t):
  t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
 def bell(x,m,r):return np.exp(-((x-m)/r)**2)
 # Hem tension gives way to small folds toward the waist and on each sleeve.
 d=.00125*np.sin(97.5*z+14*x+3.1*np.sin(y*20)+1.49*np.cos(53*x+5*z))+ .00115*np.cos(58.72*z+13.71*y+63.21*x)
 wr=d*(.115+.958*bell(z,1.065,.174)+.628*arm)
 upper=soften((z-1.095)/.174)
 if not a.female:
  # Ease the strap away from the chest as the shoulder rolls back.
  wr*=1.14
 else:
  wr-=.0091*bell(z,1.36,.166)*arm**.84
  corr=.00223*np.cos(13*np.arctan2(y+.021,abs(x)-.197)-10*z+.55*np.sin(42*z))
  wr+=corr*arm*bell(z,1.388,.112)
 delta[ix]=n[ix]*wr[ix,None]
 # Small facets share a position but can have distinct normals at the seams.
 # Average their changes in a compact neighbourhood to seal the turning.
 close=cKDTree(p[ix])
 dist,j=close.query(p[ix],k=8)
 wt=np.exp(-(dist/.0058)**2);wt/=wt.sum(1,keepdims=True)
 delta[ix]=(delta[ix[j]]*wt[:,:,None]).sum(1)
 if not a.female:
  from cabinet import NEAR
  delta+=np.load(NEAR/('dart%d.npy'%a.idx0))
 a.fit=delta.astype('f')
 shade=np.full(len(p),.048,'f')
 if 'piping' in a.original:
  trim=a.ids('piping')
  shade[ix]=np.minimum(.048,cKDTree(p[trim]).query(p[ix])[0])
  shade[z<1.133]=.048
 a.trim=shade
