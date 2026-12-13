"""Physical surface phenotype and facial action fields for the gallery patrons."""
import json, numpy as np
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
MODELS=ROOT/'geometry'/'people'
P=ROOT/'geometry'/'close'
def sat(x):
 a=np.clip(x,0.,1.)
 return a*a*(3.-2.*a)
def gaussian(x,y=0):
 return np.exp(-x*x-y*y)
def mask(q,k):
 m=list(q['materials'])
 return np.unique(q['f'][q['mi']==m.index(k)])
def values(q,k):
 d=q['v'];tags=list(q['materials'])
 meta=json.loads(str(q['meta']))
 eye=d[mask(q,'eye')]
 ex,ey,ez=eye[eye[:,0]>0].mean(0)
 mx,my,mz=d[mask(q,'mouth')].mean(0)
 rng=np.random.default_rng(k*5371+8211)
 a,b,c,g,h,j,u,v,w,m,n,dist,weight,asym=rng.uniform(-1.,1.,14)
 # Age affects the softness of the lower cheek, upper eyelid and the strength of the crease.
 old={129:.28,130:.447,131:.643,132:.817,133:.181,134:.291,135:.822,136:.462,137:.736,138:.307,139:.542,140:.297,141:.723,142:.488,143:.712,144:.661,145:.219,146:.428}.get(k,float(np.clip(meta['age']+.121+a*.153,.13,.861)))
 weight={131:-.521,133:.42,134:-.733,135:.918,136:-.286,137:.397,138:-.682,139:.818,141:.265,142:-.079}.get(k,weight)
 return (ex,ey,ez,mx,my,mz,meta,old,a,b,c,g,h,j,u,v,w,m,n,dist,weight,asym)
def bake(q,pts,ww,k,gallery):
 ex,ey,ez,mx,my,mz,meta,old,a,b,c,g,h,j,u,v,w,m,n,dist,weight,asym=values(q,k)
 man=meta['sex']=='male'
 # Distances in facial space, normalized to 72 mm from eye axis to the inside of the mouth.
 scale=np.clip((ez-mz)/.072,.784,1.176)
 x,y,z=np.transpose(pts.astype(float))
 X=x/scale;Y=(y-ey)/scale;Z=(z-ez)/scale
 s=np.abs(X);side=np.sign(X);W=ww.astype('d')/255.
 t=Z+.072
 dome=sat((.148-s)/.042)*sat((.074-Z)/.052)*sat((Z+.171)/.057)
 face=sat((.052-Y)/.066)*dome
 front=sat((.022-Y)/.035)*dome
 def part(xx,wx,zz,wz):
  return gaussian((s-xx)/wx,(Z-zz)/wz)
 # A rest-state mask, also evaluated on any hairs or spectacles which sit against the face.
 jaw=part(.056,.045,-.076,.038)*sat((.079-Y)/.076)
 cheek=part(.045,.024,-.034,.027)*face
 orbit=part(ex/scale,.024,-.004,.015)*face
 brow=part(.034,.029,.014,.012)*face
 chin=part(.005,.032,-.103,.025)*face
 nostril=part(.014,.007,-.044,.0058)*front
 nose=part(.003,.0139,-.035,.023)*front*sat((-Y-.008)/.016)
 lip=part(.002,.034,-.072,.0103)*front
 corner=part(.024,.010,-.072,.0083)*front
 nasolabial=part(.021-.49*(Z+.048),.0042,-.057,.018)*front
 cupid=part(.008,.005,-.056,.012)*front
 forehead=part(.007,.045,.035,.028)*face
 pouch=part(.032,.023,-.017-.004*sat((.053-s)/.02),.0042)*face
 glabella=part(.007,.006,.012,.015)*face
 buccal=part(.045,.024,-.066,.027)*face
 chinpad=part(.011,.029,-.091,.012)*front
 # Preserve socket depth and iris roundness around the globe. Preserve the hat and the collar.
 soften=dome*(1.-sat((Y-.041)/.024))
 f=(1.-.63*orbit)
 direction=.7+.27*side*asym
 ear=part(.081,.021,-.021,.053)*dome
 midface=part(.033,.046,-.049,.058)*face
 neck=sat((Z+.211)/.059)*sat((-.109-Z)/.064)*sat((.102-s)/.057)
 # Align mandibular and cheek breadth across the skin and spectacle arms.
 dx=soften*X*(.033*c+.063*weight*jaw+.052*weight*midface-.024*old*temples(Z))
 dx+=.0021*v*nose+.00155*w*chin+.00117*b*(jaw+cheek)*side
 dy=-.0066*j*nose-.00491*dist*chin+.00447*(old-.24)*buccal-.0046*weight*(jaw+cheek)
 dy+=.00233*h*orbit-.00342*g*brow+.00217*asym*lip*side+.0032*old*nasolabial-.0018*old*pouch
 dy+=.0026*b*nostril+.0026*m*corner+.0024*n*chinpad-.003*w*cheek
 dz=.0022*a*brow+.0017*side*u*brow-.00594*weight*jaw-.0051*w*chin-.006*old*(jaw*.717+cheek*.415)+.002*u*nose
 dz+=.00098*side*w*lip+.00269*c*corner+.022*X*dome*asym
 if gallery:
  # Retain the mounts of the wire spectacles, the hairline and the neck seam.
  q0=np.asarray([dx*f,dy*f,dz*f]).T*scale
  shape=(.013*np.tanh(q0/.013))
 else:shape=np.asarray([dx*f,dy*f,dz*f]).T*scale*.323
 # A change of jaw angle releases the soft tissue around it. The lip corners move laterally
 # as a unit with the cheek, while the mouth centre follows the skeletal hinge.
 perioral=part(.013,.027,-.069,.016)*front
 sneer=part(.013,.018,-.063,.008)*front
 upper=part(.012,.024,-.068,.0064)*front
 lower=part(.011,.025,-.077,.0064)*front
 dx2=side*(.00314*corner+.00116*lip-.00133*buccal)*direction
 dy2=-.00107*cupid+.00137*nasolabial+.00139*buccal-.00169*lower-.0016*upper+.00212*corner
 dz2=.00185*upper*direction-.00136*lower+.00238*corner*direction-.0017*jaw+.00127*sneer-.000743*chinpad
 jawopen=scale*np.asarray([dx2,dy2,dz2]).T
 # Upper and lower lid margins follow the gaze. Attenuate this correction during closure.
 gu=sat((W[:,21]+W[:,22])/.792) if W.shape[1]>22 else np.zeros_like(x)
 blink=orbit*gu
 gaze=np.zeros_like(shape)
 gaze[:,2]=scale*blink*(.00138+.00083*sat((Z+.005)/.016))
 gaze[:,1]=scale*blink*Z*.098
 # Puckering alternates with a pulled-back smile, including a sideways cheek dimple.
 a0=.82+.165*side*v
 dx3=-side*(.00333*perioral+.00291*corner+.00236*cupid)*a0
 dy3=-(.00264*perioral+.00332*lip+.00262*cupid+.0028*corner)*a0+.0018*buccal
 dz3=.00086*corner*side+.00176*lower-.00128*upper-.0016*buccal
 pursed=scale*np.asarray([dx3,dy3,dz3]).T
 # Local physical masks for pigmentation and skin sheen. Cool periorbital tones,
 # natural shadow beneath trimmed whiskers, blood flow in cheeks, ears and fingertips.
 hand=np.minimum(1.,W[:,9]+W[:,16]);fingers=sat((hand-.56)/.44)
 direct=cheek*.171+nostril*.171+.118*nose+.123*lip+.114*hand+.113*ear+.054*brow
 flush=direct*(1.+.22*u)+.056*chin
 pale=(.037*h+.036*b)*midface+.047*n*hand
 occl=.31*nostril+.16*orbit+old*(.195*pouch+.25*nasolabial+.092*glabella+.061*corner)
 occl+=.118*corner+.083*part(.013,.022,-.082,.004)*front
 stubble=(.107+.064*a+.064*old)*np.maximum(buccal*.93,front*sat((-Z-.053)/.029)*sat((.11-s)/.061))*(1.-lip*.79) if man else 0.
 warm=np.asarray([1.-.217*flush+pale-.952*occl-1.43*stubble,1.-flush+pale-.962*occl-.881*stubble,1.-.836*flush+pale-.813*occl-.541*stubble]).T
 if not gallery:warm=1.+(warm-1.)*.786
 light=.259*forehead+.537*lip+.31*nostril+.352*nose+.136*cheek+.097*orbit+.089*chin
 cool=.118*stubble+old*(.201*nasolabial+.129*pouch)+.11*glabella
 sheen=np.asarray([light,cool,face]).T
 return {a:np.float32(s) for a,s in [('Person',shape),('Diction',jawopen),('Eyelids',gaze),('Lip round',pursed),('Mantle',warm),('Flushing',sheen)]}
def temples(Z):return np.exp(-(Z/.029)**2)
def produce(k,rec,gallery=True):
 q=np.load(MODELS/(rec['key']+'.npz'))
 trim=np.load(P/(rec['file']+'.npz'))
 data={}
 for label,record in [('p',q),('x',trim)]:
  fields=bake(q,record['v'],record['w'],k,gallery)
  if k in [131,136,144] and label=='p':fields['Person']+=np.load(P/('rail%d.npy'%k))
  for name,s in fields.items():
   if label=='x' and name in ['Mantle','Flushing']:continue
   assert np.isfinite(s).all()
   data[label+name]=s
 assert data['pMantle'].min()>.07,(k,data['pMantle'].min())
 np.savez_compressed(P/('profile%d.npz'%k),**data)
 print(k,rec['name'],len(data['pPerson']),len(data['xPerson']),data['pMantle'].min().round(3),max(abs(data['pPerson']).max(),abs(data['xPerson']).max()).round(4),flush=True)
if __name__=='__main__':
 for k,rec in json.loads((P/'silver.json').read_text()).items():produce(int(k),rec)
 for g in ('extras','sundry','ribbon'):
  for k,rec in json.loads((P/(g+'.json')).read_text()).items():
   if int(k) in (556,557,558,559,560,579,580,581,582,583,584,449,450,621,622,623,609,611,626,627,614,615,536,538):produce(int(k),rec,False)
