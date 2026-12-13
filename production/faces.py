"""Secondary portrait pass. Modify only actor-specific bind attributes in the facial regions.
Keep eye masks in the orbit and fit wire rims, brows, lashes, stray hairs and skin together."""
import bpy,json
from pathlib import Path
import numpy as np
from countenance import sat,mask,MODELS,P
from upstairs import DETAIL
from handles import morph
def xyz(me):
 v=np.empty((len(me.vertices),3),'f')
 me.vertices.foreach_get('co',v.ravel());return v.astype(float)
def set_array(o,attr,data,multiply=False):
 tag=o.data.attributes[attr].data
 buf=np.empty_like(data,dtype='f')
 tag.foreach_get('vector',buf.ravel())
 new=buf*data if multiply else buf+data
 assert np.isfinite(new).all()
 if multiply:assert new.min()>.016
 else:assert abs(new).max()<.071
 tag.foreach_set('vector',np.ascontiguousarray(new,'f').ravel());o.data.update()
def sculpture(q,k,p):
 v=q['v'];eye=v[mask(q,'eye')]
 x0,y0,z0=eye[eye[:,0]>0].mean(0)
 mx,my,mz=v[mask(q,'mouth')].mean(0)
 scale=np.clip((z0-mz)/.072,.76,1.187)
 X,Y,Z=((p-np.array([0.,y0,z0]))/scale).T
 s=abs(X)
 def zone(x,a,z,h):
  return np.exp(-((s-x)/a)**2-((Z-z)/h)**2)
 head=sat((.115-s)/.028)*sat((Z+.149)/.055)*sat((.062-Z)/.028)*sat((.053-Y)/.041)
 front=head*sat((.013-Y)/.022)
 # Profile and volume, in centimeters from a common eye line.
 temple=zone(.066,.034,.007,.042)*head
 jaw=zone(.048,.04,-.079,.044)*head
 chin=zone(.009,.027,-.107,.018)*front
 lips=zone(.012,.023,-.072,.011)*front
 lower=zone(.011,.015,-.075,.0057)*front
 angle=zone(.026,.009,-.072,.008)*front
 orbit=zone(.032,.021,.0,.015)*head
 roll=zone(.029,.021,-.017+.11*(s-.03),.005)*head
 bag=zone(.027,.023,-.0118+.172*(s-.03),.0062)*head
 cheek=zone(.043,.023,-.036,.021)*head
 plane=zone(.049,.021,-.061,.019)*head
 nose=zone(.004,.014,-.037,.016)*front
 wing=zone(.014,.007,-.043,.0068)*front
 bridge=zone(.005,.010,-.01,.021)*front
 crease=zone(.022-.321*(Z+.048),.0037,-.056,.022)*front
 fold=zone(.032-.31*(Z+.056),.0086,-.053,.019)*front
 arch=zone(.037,.022,.013,.011)*head
 cut=zone(.007,.0039,.015,.014)*front
 # Gape and facial tension are already animated. Stagger the resting line of the lips.
 rim=zone(.026,.007,-.073,.006)*front
 offset=1.+np.sign(X)*.13
 rng=np.random.default_rng(k*3827)
 # Leave space between hat crown and upper skull. Do not scale an eyeball.
 a,b,c,d,e,f,h,r,span=profiles.get(k,(*rng.uniform(-.87,.81,7),rng.uniform(.21,.66),rng.uniform(-1.,1.)))
 u,cc,smile,brow,lip=rng.uniform(-1.,1.,5)
 j=1.-.744*orbit
 dx=X*(.099*a*jaw+.041*h*temple+.071*b*cheek+.069*b*plane)+np.sign(X)*(.0029*e*wing+.0023*f*angle+.0021*a*chin)+.00198*cc*nose
 dy=-.0077*c*nose-.0035*e*wing-.0062*d*chin-.0038*lip*lower-.0025*span*bridge
 dy+=-.0052*b*cheek+.0015*u*jaw-.0061*b*plane+.0028*r*roll-.0024*r*bag+.0029*r*crease-.0019*r*fold-.0018*brow*arch
 dy+=.0018*r*cut+.00097*cc*angle
 dz=-.0068*d*chin-.0021*d*lips-.0067*a*jaw-.0032*c*nose+.0023*f*angle+.0024*smile*rim-.0013*r*roll+.0026*brow*arch*offset-.0026*r*cheek
 delta=scale*np.stack([dx*j,dy*j,dz*j],axis=-1)
 delta=.0113*np.tanh(delta/.0113)
 # Additional red and yellow pigment is strongest at the sides of the nose and lower lip.
 skin_rgb=tints.get(k,(1.,.99,.982))
 tint=1.+(np.asarray(skin_rgb)-1.)*head[:,None]
 warm=.111*cheek+.063*jaw+.153*wing+.086*lower+.054*nose
 age=r*(.166*roll+.087*cut+.212*crease+.088*plane+.065*angle+.037*bag+.073*orbit)
 if k in (136,139,141):
  # Cooler shadow on the jaw where the grain of a beard is still visible.
  whisker=sat((s-.012)/.026)*sat((-Z-.038)/.05)*head+.463*chin
  tint*=1.-whisker[:,None]*np.array([.111,.063,.029])
 glow=1.+.108*bag+.058*fold+.124*angle+.056*jaw+.083*chin-age
 tint*=glow[:,None]*np.stack([1.+.11*warm,1.-.526*warm,1.-.41*warm],axis=-1)
 return delta,tint
profiles={
 131:(-.24,.25,-.48,.03,-.18,.63,-.12,.24,.19),
 133:(-.39,.51,-.16,-.24,.37,.83,.34,.45,-.81),
 134:(-.71,.68,-.42,-.28,-.4,.57,.04,.24,-.09),
 135:(.91,.89,.43,.537,.53,-.55,.65,.87,.4),
 136:(-.43,-.54,.79,.59,-.26,.35,.26,.81,-.04),
 137:(.7,.79,-.63,-.42,.123,-.06,.21,.91,-.36),
 138:(-.63,-.522,.15,.25,-.18,.42,-.35,.15,.32),
 139:(.24,-.35,.21,.22,.34,-.458,.47,.724,.43),
 141:(.38,.137,.82,-.742,.287,-.159,.23,.911,.72)}
tints={131:(.98,.93,.872),132:(.796,.711,.67),133:(1.033,1.019,1.024),
134:(1.021,.971,.922),135:(.881,.753,.648),136:(1.1,1.086,1.079),
137:(.887,.769,.742),138:(1.143,1.08,.992),139:(.891,.772,.698),
140:(.982,.946,.915),141:(.667,.591,.566),142:(1.065,1.01,.956)}
def apply(sc):
 for key,rec in json.loads((P/'silver.json').read_text()).items():
  k=int(key)
  q=np.load(MODELS/(rec['key']+'.npz'))
  for j,n in enumerate([rec['name'],'North gallery • dress details '+key,DETAIL+key]):
   o=sc.objects[n]
   delta,mel=sculpture(q,k,xyz(o.data))
   if j<2:set_array(o,'Person '+key,delta)
   elif abs(delta).max()>.00008:morph(o,delta,'Curls and rims • '+key,'Fitting '+key,[(1,0.),(746,0.),(814,1.),(1440,1.)])
   if j==0:
    set_array(o,'Mantle '+key,mel,True)
    print('Skin detail',k,round(abs(delta).max(),4),round(mel.min(),3),round(mel.max(),3),flush=True)
 sc.frame_set(1);bpy.context.view_layer.update()
 return 18
