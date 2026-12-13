"""Expressions in two conversations as the moving camera passes the clock.
All controls are ordinary pose channels and blend weights stored in Blender.
"""
import math,json,bpy
import numpy as np
from pathlib import Path
from countenance import values,sat,mask,P,MODELS
from reactionpass import Actor,Pose,xq,yq,zq,arc,pulse,cue
from finishes import node,connect,vec
from splash import start_nodes,output
from wetwool import fill
from reply import glide
TAG='A remark across the rail'
KEY='Shared glances'
SS=json.loads((P/'silver.json').read_text())
RANGE=(951,1048)
# Weight on the lips, the lifted cheek, the brow, pursing, width of the mouth,
# and the lower face as it goes through a small asymmetric vowel.
CURVES={
137:[
 [(952,0),(958,.27),(963,.55),(967,.44),(974,.703),(981,.428),(986,.84),(991,.64),(1005,.149),(1018,.0)],
 [(951,0),(956,1.0),(961,.553),(966,-.182),(972,.54),(978,.34),(981,.149),(987,.81),(994,-.084),(1002,.28),(1021,0)],
 [(954,0),(956,.496),(959,.0),(964,.992),(968,-.03),(973,.05),(977,.604),(980,.37),(985,.0)],
 [(955,0),(960,.28),(964,-.121),(969,.0),(972,.915),(976,.59),(979,.08),(984,0)],
 [(955,0),(960,.527),(966,.938),(972,-.416),(979,-.62),(986,.21),(992,.038),(1001,0)]],
138:[
 [(951,0),(960,.14),(967,.52),(974,.207),(979,.63),(986,1.05),(990,.90),(995,.82),(1006,.36),(1012,.06),(1023,.111),(1034,0)],
 [(953,0),(961,-.29),(969,.00),(973,.67),(977,.592),(982,.94),(988,.61),(998,.25),(1008,-.26),(1020,0)],
 [(970,0),(974,.21),(977,.796),(980,.27),(984,.0),(988,.31),(991,.713),(994,.0),(999,.0)],
 [(961,0),(971,.18),(976,.05),(980,.32),(984,.97),(990,.23),(992,.17),(996,.76),(1000,.0)],
 [(962,0),(975,-.218),(979,-.56),(984,.72),(989,.317),(992,-.37),(999,.2),(1004,0)]],
141:[
 [(954,0),(960,.13),(974,.64),(985,.4),(991,.272),(999,.806),(1007,1.0),(1015,.687),(1033,.232),(1039,0)],
 [(955,0),(960,-.12),(968,.61),(981,.288),(989,.117),(997,.72),(1004,.49),(1012,.0),(1028,0)],
 [(995,0),(1002,.24),(1006,.891),(1009,.071),(1013,.651),(1016,.0)],
 [(994,0),(1003,.48),(1006,.02),(1009,.79),(1014,.17),(1018,0)],
 [(994,0),(1004,-.345),(1008,.842),(1012,.065),(1016,0)]],
142:[
 [(951,0),(960,.37),(968,.62),(974,.53),(982,.15),(987,.31),(991,.66),(997,.45),(1004,.87),(1012,.58),(1025,.231),(1031,.0)],
 [(951,0),(956,.34),(963,.95),(967,.767),(974,.04),(980,-.188),(986,.24),(995,.87),(1002,.78),(1010,-.106),(1024,.0)],
 [(954,0),(957,.35),(962,.096),(965,.811),(971,.0),(980,.581),(983,.0),(989,.74),(993,.0),(1002,.51),(1008,.0)],
 [(953,0),(959,.78),(963,.18),(967,.14),(971,.854),(976,.22),(982,.0),(990,.04),(992,.81),(999,.07),(1004,.633),(1012,.0)],
 [(953,0),(959,.437),(965,.638),(971,-.81),(978,-.45),(981,.61),(989,.751),(995,-.261),(1007,-.612),(1014,.0)]]}
def conversation(k,p):
 f=p.frame
 g=arc(f,951.,956.,1023.,1048.)
 if g<1.e-6:return
 hit=lambda j,d:pulse(f,j,d)
 def place(points,end):
  # Let the jaw finish each syllable before the next lip closure.
  q=arc(f,points[0][0],points[0][0]+2.,end-2.,end)
  v=cue(f,points)
  p.blend('Jaw',xq(v),q)
 if k==137:
  place([(952,.421),(954.5,4.71),(956.731,.36),(960.54,8.25),(962.57,4.77),(964.13,10.67),(966.,6.121),(968.55,.02),(970.1,2.57),(972.72,9.86),(975.2,4.68),(977.3,1.61),(979.21,6.04),(981.02,3.37),(984.275,.4),(987.55,.81),(992.5,.39)],992.5)
  weight=arc(f,952.,959.,979.,989.)
  reply=arc(f,968.,972.,978.,986.)
  p.glance(-3.76*weight+4.9*reply+2.857*hit(989.,3.3),2.27*weight-4.08*hit(968.,3.38)-1.67*hit(976.,2.37)+1.73*hit(984.,4.45),-2.48*weight+3.17*reply)
  p.eyes(13.2,-1.7,arc(f,952.,955.,967.,969.73))
  p.eyes(7.78,-4.3,arc(f,967.,969.5,975.,977.5))
  p.eyes(12.4,.6,arc(f,976.,978.,984.,988.))
  p.blink(squint=.046*weight+.205*hit(987.,3.0))
 elif k==138:
  place([(973,.1),(975,.38),(977.13,2.873),(979.3,.27),(983.45,7.99),(985.68,6.1),(988.37,.21),(991.066,5.713),(992.75,3.48),(994,.87),(996.55,5.22),(998.5,1.8),(1002.75,.51),(1006.,.24)],1006.)
  got=arc(f,970.,978.,988.,1004.)
  nod=hit(977.8,2.24)-.39*hit(981.5,3.)
  p.glance(3.38*arc(f,954.,966.,974.,981.)-3.08*got,-5.886*nod-1.67*got+4.54*hit(984.3,3.75)-3.*hit(993.,3.71),3.77*got+2.8*hit(1000.,3.37)-1.7*hit(964.,3.443))
  p.eyes(-14.38,-8.42,arc(f,964.7,966.65,971.,974.))
  p.eyes(-8.3,.9,arc(f,972.,974.,983.,986.))
  p.eyes(-13.67,-2.6,arc(f,984.,986.,998.,1001.))
  p.blink(squint=.19*hit(985.7,4.)+.092*hit(991.23,3.44))
 elif k==141:
  # The existing head turn and those of the man are left to the body rig.
  place([(998.,.36),(1001.2,1.8),(1003.6,5.52),(1005.4,.327),(1008.17,7.61),(1011.6,.043),(1013.6,4.7),(1016.1,.41),(1021.,.2)],1021.)
  p.blink(squint=.15*hit(1008.3,4.1))
 elif k==142:
  place([(953.,.81),(955.28,.23),(957.273,2.98),(960.32,6.145),(962.1,.37),(965.29,10.32),(967.27,7.206),(968.91,.713),(971.503,8.58),(974.619,4.12),(976.015,6.04),(978.243,.5),(980.31,6.441),(982.48,3.82),(985.03,.63),(987.65,6.115),(990.07,.908),(992.463,7.874),(995.17,1.21),(998.448,1.006),(1001.4,5.123),(1003.8,3.37),(1006.27,7.16),(1010.31,.85),(1014.,.23)],1014.)
  p.blink(squint=.186*hit(974.3,4.9)+.137*hit(1004.1,5.69))
def flesh(d,geo,body,part,k):
 # Fit each muscle group in anatomical millimetres from the eyes and mouth.
 ex,ey,ez,mx,my,mz=values(d,k)[:6]
 mm=(ez-mz)/72.
 pts=geo['v'];w=geo['w'].astype(float)
 X,Y,Z=((pts-np.array([0.,ey,ez]))/mm).T
 s=np.abs(X)
 side=np.tanh(X/3.)
 valid=np.zeros(len(pts))
 for j,n in enumerate(geo['materials' if body else 'mats']):
  if n in ('skin','brow','hair','browhair','umberhair','sunhair','hairbase','shade'):
   valid[geo['f'][geo['mi']==j].ravel()]=1.
 valid*=1.-sat((w[:,23]+w[:,24])/255.)
 support=valid*sat((Z+140.)/31.)*sat((59.-Z)/27.)*sat((95.-s)/21.)*sat((44.-Y)/34.)
 front=sat((12.-Y)/19.)
 def spot(x,y,z,h):
  return np.exp(-(((s-x)/y)**2+((Z-z)/h)**2))
 def out(x,y,z):
  u=np.column_stack(np.broadcast_arrays(x,y,z))
  v=np.float32(mm*support[:,None]*u)
  assert np.isfinite(v).all() and abs(v).max()<.012
  return v
 # Each face has a different dominant side. The cheek rolls up against
 # the orbit as a smile starts. The lower lid responds without moving the eye.
 favor=1.+{137:.17,138:-.26,141:.163,142:-.21}[k]*side
 mouth=spot(8.5,19.,-72.,7.98)*front
 lips=spot(5,23.,-72.,10.5)*front
 lip=spot(12.,20.,-68.,6.63)*front
 chin=spot(10.,31.,-94.,16.)*front
 corner=spot(23.,10.,-71.1,8.)*front
 corner2=spot(23.,14.,-71.,14.)*front
 cheek=spot(43.,20.,-36.,16.)
 pouch=spot(49.,19.,-53.,18.)
 jaw=spot(46.,22.,-84.,24.)
 crease=spot(22.-.425*(Z+49.),4.7,-58.,17.)*front
 ala=spot(13.,9.,-42.,10.)*front
 rim=spot(34.,17.,-12.5,5.93)
 arch=spot(31.,20.,15.2+(s-27.)*.13,10.)
 outer=spot(50.,14.,11.,8.)
 orbital=spot(32.,20.,.0,9.5)
 nose=spot(3.,10.,-37.,12.5)*front
 bridge=spot(3.,7.,-23.,21.)*front
 # Different lower faces and markedly different profiles in side view.
 a,b,c,h,i={137:(1.,.73,-.46,1.,-.62),138:(-.912,-.581,1.,.26,1.),141:(.24,.273,.62,.728,-.51),142:(.527,-1.,.52,1.,-.62)}[k]
 fold=spot(34.-.421*(Z+58.),8.23,-55.,16.)*front
 sidejaw=spot(53.,26.,-73.,25.)
 e=1.-.96*orbital
 resting=out(e*side*(a*(1.38*jaw+1.46*sidejaw)+b*1.24*cheek-.83*c*ala),
  e*(-3.55*c*nose+1.33*i*bridge-.91*c*ala-2.09*i*chin+1.71*h*crease-1.193*h*fold-.72*b*rim-1.37*b*pouch),
  e*(2.03*c*nose+1.1*b*lip-1.52*b*chin+1.84*i*corner+.79*c*ala-.77*h*rim))
 smile=out(side*favor*(2.286*corner+1.272*corner2+1.512*ala+1.675*pouch-1.74*crease),
           favor*(1.72*corner-.51*lip-2.57*cheek+1.13*crease-1.27*fold-1.274*rim),
           favor*(3.62*corner+1.38*corner2+1.113*lip+3.41*cheek+1.18*rim+2.64*pouch+1.33*ala-.43*chin))
 brow=out(favor*side*(.777*arch+.321*outer),-favor*(1.314*arch+.744*outer),favor*(4.132*arch+1.367*outer))
 rounde=out(-side*(2.008*corner+.91*mouth),-3.443*mouth-1.423*corner-.532*ala,1.118*lip-.743*corner-.247*chin)
 wide=out(side*favor*(3.396*corner+.627*mouth),1.542*corner-.567*lip+.872*crease,1.08*corner+.992*lip+.705*ala)
 skew=out(1.317*lips+.83*corner2+.731*chin,side*(1.428*corner+.673*jaw+.631*ala),side*(1.467*corner+.562*mouth+.445*jaw))
 return (resting,smile,brow,rounde,wide,skew)

def shape(k,ob,trim):
 record=SS[str(k)]
 with np.load(MODELS/(record['key']+'.npz')) as q,np.load(P/(record['file']+'.npz')) as r:
  skin=flesh(q,q,True,'face',k)
  hair=flesh(q,r,False,'trim',k)
 t,geo=start_nodes(KEY+' • '+str(k));acc=None
 for i,(name,times) in enumerate(zip(['Profile','Smile','Brows','Projection','Spread','Asymmetry'],[[(850.,0.),(865.,1.),(1126.,1.),(1147.,0.)]]+CURVES[k])):
  channel='Remark • '+name
  for o,v in [(ob,skin[i]),(trim,hair[i])]:fill(o,channel,v)
  y=520-470*i
  va=node(t,'ShaderNodeValue',-1358,y-248);va.label=name
  switch=glide(t,va,times)
  pos=node(t,'GeometryNodeInputNamedAttribute',-1360,y,data_type='FLOAT_VECTOR')
  connect(t,pos,'Name',channel)
  term=vec(t,'SCALE',pos,switch,-1106,y)
  acc=term if acc is None else vec(t,'ADD',acc,term,-853+201*(i-1),378-263*i)
 m=node(t,'GeometryNodeSetPosition',329,720)
 connect(t,m,'Geometry',geo)
 connect(t,m,'Offset',acc)
 output(t,m,621,795)
 t.animation_data.action.name='Syllables and reactions • '+str(k)
 for o in (ob,trim):
  mod=o.modifiers.new(TAG,'NODES');mod.node_group=t
  o.modifiers.move(len(o.modifiers)-1,0)
  o.data.update();o.update_tag()
 return max(round(float(np.linalg.norm(v,axis=-1).max()*1000.),3) for v in skin)
def apply(sc):
 result={}
 for k in CURVES:
  face=sc.objects[SS[str(k)]['name']]
  trim=sc.objects['North gallery • dress details '+str(k)]
  rig=face.parent
  a=Actor(rig)
  assert TAG not in a.action
  moved=a.perform(k,RANGE,conversation)
  assert 'Jaw' in moved
  a.action[TAG]=len(moved)
  a.action.update_tag();rig.update_tag()
  result[k]=(len(moved),shape(k,face,trim))
 return result
def verify(sc):
 result={}
 for k in CURVES:
  face=sc.objects[SS[str(k)]['name']]
  trim=sc.objects['North gallery • dress details '+str(k)]
  t=face.modifiers[TAG].node_group
  assert trim.modifiers[TAG].node_group==t
  fcs=t.animation_data.action.fcurves
  assert len(fcs)==6
  assert all(abs(fc.evaluate(f))<1e-7 for fc in fcs for f in (1,847.87,848.16,1149.836,1152.469,1440.))
  result[k]=face.parent.animation_data.action[TAG]
 return result
