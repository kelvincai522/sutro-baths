"""Cheeks, brows, upper lip, nasolabial folds and knuckle flexion in each performer's bind space."""
from gestures import *
from castdetails import ROLES
from variety import lineup,first
from cabinet import WINDOWS
import math
def shape(q,pts,ww,k,emotion):
 def centers(key):
  return q['v'][np.unique(q['f'][q['mi']==list(q['materials']).index(key)])]
 ex,ey,ez=centers('eye').mean(0)
 mx,my,mz=centers('mouth').mean(0)
 scale=(ez-mz)/.073
 scale=np.clip(scale,.795,1.175)
 x,y,z=pts.T
 s=np.abs(x)
 front=ease(y,ey+.067,ey-.006)*ease(z,ez+.122,ez+.066)*ease(z,mz-.077,mz-.012)
 def bell(a,b,c,d):
  return np.exp(-((s-a*scale)/(b*scale))**2-((z-c)/(d*scale))**2)
 side=np.sign(x);skew=np.sin(k*11.45)
 lips=bell(.026,.014,mz+.0002,.0167)
 arc=bell(.036,.036,mz+.005,.037)
 cheek=bell(.044,.032,ez-.035,.027)
 line=bell(.031-(mz+.014-z)*-.235,.0039,mz+.011,.024)
 brow=bell(.033,.031,ez+.021,.012)
 orbit=bell(.032,.022,ez-.014,.009)
 fold=bell(.041,.018,ez+.002,.022)
 forehead=bell(.011,.013,ez+.017,.01)
 smile,sq,furrow=emotion
 a0=.764+.236*side*skew
 dz=(.0067*lips+.00186*arc+.003*cheek)*smile*a0+.00161*sq*orbit-.00159*sq*fold
 dx=side*(.0039*lips*smile-.00247*forehead*sq-.0019*sq*brow+.0017*smile*cheek)*a0
 dy=smile*(.00381*lips-.0027*cheek+.00162*line)*a0-.0014*sq*fold
 dz+=brow*(.0051*furrow*(1.+.38*side*skew)-.00163*sq)+forehead*.0023*furrow
 # The eyes stay round. Eyelids and lashes belong to the nearby skin.
 if ww.shape[1]>=25:
  front*=np.clip(1.-(ww[:,23]+ww[:,24]).astype(float)/255.,0.,1.)
 return (np.column_stack((dx,dy,dz))*front[:,None]).astype('f')
def fingers(q,pts,ww,k,key,amount0):
 b=Body(key,np.array([0.,1.]))
 out=np.zeros_like(pts)
 for j,sign in [(9,1),(16,-1)]:
  if k==556 and j==16 or k==443:continue
  amount=amount0*(1.+sign*.143*np.cos(1.74*k))
  axis=b.corr[j].T@fingerbasis(b,j,-sign)
  ids=ww[:,j]>16
  if ids.sum()==0:continue
  a=(pts[ids]-b.sk[j,0])@axis
  t,u,v=a.T;size=b.s*.972
  w=u*sign
  thumb=ease(w,.032*size,.061*size)*ease(t,.017,.063)
  # Flex through three hinges. Knuckles farthest from the index close first.
  flex=amount*(1.+.266*np.clip(-w/.047,-1.,1.))
  center=.006-.016*ease(w,-.031,.041)
  h=v.copy()
  r=t.copy()
  major=ease(t,.084*size,.141*size)
  t2=(t-.095*size)
  for off,deg0,ext in [(.099,19.61,.008),(.143,24.78,.009),(.178,12.1,.0045)][::-1]:
   joint=(off-.016*ease(w,.0,-.039))*size
   dx=t-joint;d=v-center
   # Distal to proximal with a broad falloff across each crease.
   phi=flex*deg0*deg*ease(dx,-ext,ext)*(1.-thumb)
   p0=r-joint;q0=h-center
   r=joint+p0*cos(phi)-q0*sin(phi)
   h=center+p0*sin(phi)+q0*cos(phi)
  b0=sign*(w*(1.-.121*ease(t,.091,.163)*(1.-thumb)))
  flexion=amount*thumb*.508
  t1=r-.052;u1=b0*sign-.031
  bend=np.column_stack([.052+t1*cos(flexion)+u1*sin(flexion),sign*(.031+u1*cos(flexion)-t1*sin(flexion)),h+.0062*thumb*amount])
  gain=ease(ww[ids,j].astype(float),23.,176.)
  out[ids]=((bend-a)@axis.T)*gain[:,None]
 return np.float32(out)
# event in frame units, expression, and flexion while responding
def cues():
 d={}
 def add(k,fr,s,q,f,base,gr,exp=None):
  t=fr;many=exp if exp is not None else [(t-28,.06),(t-11,.17),(t-1,.81),(t+5,1.),(t+21,.39),(t+33,.08)]
  start=443 if k in first else 586
  end=503 if k in first else 615
  haps=[(1,0.),(start,0.),(end,.17)]+[(fr0,w) for fr0,w in many if fr0>end and fr0<1434]+[(1440,.03)]
  d[k]=(s,q,f,base,gr,haps)
 add(443,594,-.517,.76,-.72,0,0,[(520,.2),(554,.29),(576,.46),(591,.847),(596,1.),(603,.66),(615,.055)])
 for i in (445,545,546,547,548,549,550,551,552,613):
  add(i,609+(i%6),.72 if i%3 else -.156,.74,-.29 if (i%3) else .84,.424,.156,[(541,.15),(580,.28),(598,.311),(606,.42),(611+i%6,1.),(632,.17)])
 for k,fr in [(556,820),(557,834),(558,843),(559,844),(560,830),(579,840),(580,831),(581,821),(582,815),(583,826),(584,831),(554,720),(555,733),(534,1333),(536,1340),(538,1335),(605,1372),(609,1230),(610,1197),(611,1201),(620,1114),(621,1084),(622,1075),(623,1107),(626,989),(627,1093),(614,1165),(615,1181)]:
  if k==605:continue
  amount=.433 if k not in [557,583,623] else .167
  add(k,fr,.693 if k%3 else -.22,.64,.891 if k%2 else -.35,amount,.18)
 for k,fr in [(79,722),(83,1133),(449,1331),(450,1410)]:
  add(k,fr,.49,1.,-.86,.239,.413,[(fr-44,.16),(fr-26,.376),(fr-11,.51),(fr+1,1.),(fr+7,.96),(fr+16,.08)])
 add(444,827,-.105,.69,-.56,.116,.084,[(762,.42),(788,.23),(808,.81),(823,.42),(838,.912),(855,.141)])
 for k,fr in [(131,935),(132,931),(133,934),(134,930),(135,946),(136,955),(137,998),(138,1003),(139,1006),(140,1007),(141,982),(142,1023)]:
  add(k,fr,.917 if k%4 else -.23,.441,.713 if k%2 else -.11,.402,.16,[(fr-32,.114),(fr-24,.29),(fr-6,.933),(fr+9,.62),(fr+11,.693),(fr+19,1.),(fr+41,.38),(fr+55,.051)])
 return d
def bake():
 data={}
 for name,prefix in [('extras','Sea bathing • '),('sundry','Sea bathing • '),('ribbon','Bathers at the rail • '),('silver','North gallery • dress details ')]:
  data.update({int(k):(p['name'],p['key'],p['file'],prefix+k) for k,p in json.loads((NEAR/(name+'.json')).read_text()).items()})
 for role,k in [('Swan',444),('Toboggan',79),('Warm plunge',83)]:
  name,key=ROLES[role][:2]
  data[k]=name,key,'swept_'+key,role+' • hair and beads'
 notes={}
 for k,(s,q,f,base,gr,timing) in cues().items():
  if k not in data:raise KeyError(k)
  name,key,extra,alias=data[k]
  player=np.load('geometry/people/'+key+'.npz')
  record=dict(name=name,extra=alias,times=timing,first=k in first,key=key,base=base)
  notes[k]=record
  arrays={}
  for tag,src in [('body',player),('trim',np.load(NEAR/(extra+'.npz')))]:
   v=src['v'].astype('d');w=src['w']
   grip=fingers(player,v,w,k,key,1.0) if base else np.zeros_like(v)
   talk=shape(player,v,w,k,(s,q,f))
   arrays[tag]=(grip*gr+talk).astype('f')
   arrays[tag+'base']=(grip*base).astype('f')
   assert np.isfinite(arrays[tag]).all()
   print(k,tag,len(v),talk.min().round(4),talk.max().round(4),np.linalg.norm(grip,axis=1).max().round(3))
  np.savez(NEAR/('liveliness%d.npz'%k),**arrays)
 (NEAR/'looks.json').write_text(json.dumps(notes))
if __name__=='__main__':bake()
