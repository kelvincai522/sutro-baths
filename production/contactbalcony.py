from gripcheck import *
from pathlib import Path
R=np.array([0.,79.632,P+.985+.0285])
rails={131:2,136:7,144:15}
def info(k):
 i=rails[k]
 u=json.load(open('geometry/perf/north.json'))['people'][i]
 b=forearm('north',i,u['key'])
 player=np.load('geometry/people/'+u['key']+'.npz')
 return u,b,player
def transform(b,j):
 xyz=b.point(j)-R
 rot=b.world@b.Q[:,j]
 tr=b.fr()
 f=np.argmin(abs(tr-950))
 sel=np.where((tr>765)&(tr<1130))[0]
 return xyz,rot,f,sel
def xyzmm(x):return (x*1e3).round(2)
def measure(b,player,j,k):
 xyz,rot,f,sel=transform(b,j)
 print(k,j,'wrist',xyzmm(xyz[f]),'drift',xyzmm(np.ptp(xyz[sel],0)),np.ptp(rot[sel],0).max().round(5))
 mask=player['w'][:,j]>180
 src=player['v'][mask].astype(float)
 O=(src-b.sk[j,0])@rot[f].T+xyz[f]
 # Compare the largest extent of the expression.
 delta=np.load('geometry/close/liveliness%d.npz'%k) if k!=144 else None
 adj=delta['bodybase'][mask]+delta['body'][mask] if delta else np.zeros_like(src)
 A=(src+adj-b.sk[j,0])@rot[f].T+xyz[f]
 pts=O[:,1:];dst=A[:,1:]
 for q in [pts,dst]:
  dist=np.maximum(q[:,1],abs(q[:,0])-.08)
  print('gap',xyzmm(dist.min()),(dist<0.).sum(),'of',len(q),'touching',(dist<.0015).sum())
 print('Cross-section Y, before, after')
 for g in range(-242,56,14):
  row=[g]
  for q in [pts,dst]:
   ix=np.abs(q[:,0]*1000.-g)<7.
   if not ix.any():row+=[' - ',' - '];continue
   row+=list(map(str,xyzmm(np.percentile(q[ix,1],[0,100]))))
  print(*row)
if __name__=='__main__':
 print(R)
 for k in rails:
  u,b,player=info(k)
  for j in [9,16]:measure(b,player,j,k)
def sat(x):
 a=np.clip(x,0.,1.)
 return a*a*(3.-2.*a)
def drape(k,dbg=False):
 u,b,player=info(k)
 result=np.zeros_like(player['v'])
 for j in (9,16):
  xyz,rot,f,sel=transform(b,j)
  mask=player['w'][:,j]>0
  wt=sat((player['w'][mask,j].astype('d')-21.)/178.)
  src=player['v'][mask].astype(float)
  O=(src-b.sk[j,0])@rot[f].T+xyz[f]
  delta=np.load('geometry/close/liveliness%d.npz'%k) if k!=144 else None
  adj=delta['bodybase'][mask]+delta['body'][mask]*.715 if delta else np.zeros_like(src)
  A=(src+adj-b.sk[j,0])@rot[f].T+xyz[f]
  s=(1. if j==9 else -1.)
  q=O.copy();q[:,0]-=xyz[f,0]
  q[:,0]*=s
  # Close the wrist slightly and distribute the weight across the outer heel of the hand.
  width,bend,taper,angle={131:(.968,.081,.193,.321),136:(.945,.087,.165,.456),144:(.948,.074,.207,.362)}[k]
  art=O.copy()
  x,y,z=q.T
  h=xyz[f,1]
  d=h-y
  spread=sat((d-.012)/.096)
  drape=sat((d-.024)/.091)
  idx=sat((x+.081)/.111)
  variation=s*np.sin(k*3.11)
  g=(.89+.25*idx-.123*variation)
  rot0=bend*(1.+.122*variation)
  roll=.09+s*.026 if k==136 else .067+s*.032
  z0=(z-.037)*np.cos(roll)+np.maximum(x,-.033)*np.sin(roll)+.037
  x0=(x*np.cos(roll)-(z-.037)*np.sin(roll))
  y0=y*np.cos(rot0)-(z0-.035)*np.sin(rot0)
  z0=y*np.sin(rot0)+(z0-.035)*np.cos(rot0)+.035
  d1=-y0
  # Fingers drape from the metacarpal heads at the outer edge of the mahogany cap.
  hinge=.113+.022*(-x0/.122)+.003*variation
  theta=angle*g*sat((d1-hinge+.012)/.028)
  t1=d1-hinge;d0=z0-.021
  r0=hinge+t1*np.cos(theta)+d0*np.sin(theta)
  z0=.021-t1*np.sin(theta)+d0*np.cos(theta)
  # A little adduction; the hand on the right of the image has more weight on the heel.
  x0=x0*width+(.008-.012*variation)*drape
  z0-=.003+.002*sat((d+.006)/.057)+.0073*np.exp(-((x+.048)/.027)**2-((d-.069)/.047)**2)
  z0+=.0017*s
  # Surface contact of the palm with the top. The fingertip and the thumb can turn beyond the bevel.
  top=.000457+.00085*np.logaddexp(0.,(z0-.000457)/.00085)
  z0+=(top-z0)*(1.-sat((r0-.081)/.017))
  # The quarter-round has a 4 mm radius.
  vertex=np.maximum(.081-r0,0)*sat((.004-z0)/.004)
  r0+=vertex*sat((r0-.079)/.002)
  art[:,0]=x0*s+xyz[f,0];art[:,1]=-r0;art[:,2]=z0
  # Volume deformation ends at the sleeve. Fold the last correction into the actor's rest coordinates.
  change=(art-A)*wt[:,None]
  from palmrelax import relax
  ex=delta['body'][mask]@rot[f].T if delta else np.zeros_like(A)
  source=(player['v']-b.sk[j,0])@rot[f].T+xyz[f]
  base=source.copy();base[mask]=A+change
  gain=np.zeros(len(player['v']));gain[mask]=wt
  mov=base.copy()*0.;mov[mask]=ex
  pm=relax(source,base,gain,player['f'],mov)
  change=pm[mask]+O-A
  result[mask]=change@rot[f]
  for pose in [-.715,.0,.285]:
   test=A+change+pose*ex
   sep=np.maximum(np.abs(test[:,1])-.08,test[:,2])
   index=player['w'][mask,j]>163
   print(k,j,pose,'clearance mm',xyzmm(sep[index].min()),'touching',np.sum((abs(sep)<.00152)&index),'interfering',np.sum((sep<0)&index),'shift',np.max(np.linalg.norm(change,axis=1)).round(4))
 return result
