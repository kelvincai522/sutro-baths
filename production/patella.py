"""Knees bent at the ends of the boards. Sculpt a light-bearing plane on
the tibia, tendons, the patella and the hem pushing into the thigh.
The extra layers on the suit and body are displaced together.
"""
from finishes import *
from handles import morph
from onlookers import actor,company,current
from wetwool import fill
from damask import weight
from pathlib import Path
P=Path(__file__).resolve().parent/'geometry'
def smooth(x):
 x=np.clip(x,0.,1.)
 return x*x*(3.-2.*x)
def sculpt(points,joints,weights,k):
 # Local X measured outwards from the line through the knee, Z from patella
 v=points.astype(float)
 side=np.sign(v[:,0])
 x=np.abs(v[:,0]);y=v[:,1];h=v[:,2]
 h0=joints[11,0,2];x0=joints[11,0,0];y0=joints[11,0,1]
 scale=abs(h0)/.427
 z=(h-h0)/scale
 u=(x-x0)/scale+.107*z+.0053
 t=(y-y0)/scale
 thigh=np.clip(weights[:,[10,11,17,18]].sum(1),0.,1.)
 knee=smooth((.238-z)/.096)*smooth((z+.313)/.11)*smooth((thigh-.04)/.63)
 front=smooth((.014-t)/.048)
 def peak(q,focus,spread):return np.exp(-((q-focus)/spread)**2)
 # A short transition to the tendon, and two hollow triangles on either side.
 cap=peak(u,-.003,.033)*peak(z,.005,.042)*front
 tendon=peak(u,.001,.017)*peak(z,-.057,.063)*front
 hollow=peak(abs(u),.034,.012)*peak(z,-.018,.038)*front
 tuck=peak(u,.002,.038)*peak(z,-.041,.011)*front
 ridge=peak(u,.0006-.045*z,.014)*peak(z,-.183,.132)*front
 teardrop=peak(u,-.032,.026)*peak(z,.078,.048)*front
 bicep=peak(u,.044,.027)*peak(z,.116,.083)*front
 joint=peak(z,.007,.041)*peak(t,-.003,.035)*peak(abs(u),.052,.029)
 crest=peak(z,-.063,.023)*peak(t,.008,.038)*peak(abs(u),.053,.032)
 # Use the same line and profile on the jersey, its trim and wet stitches.
 sidewall=peak(u,.077,.051)*smooth((.064-t)/.117)
 hem=peak(z,.153,.008)*front
 lean=np.sin(76.*t+19.*u+5.*side)
 fold=.202+.162*(u+.01)+.011*lean+.006*side
 wrinkle=peak(z,fold,.014)-.6*peak(z,fold+.018,.011)+.68*peak(z,fold+.041,.009)
 wrinkles=wrinkle*(.61*front+.44*sidewall)
 side_wt=(.57+side*.07)*(.73+.16*np.sin(11.83*z+k))
 dx=side*(.0063*joint-.0037*crest+.0043*bicep-.0047*teardrop+.0033*sidewall*wrinkle)*knee
 dy=knee*(-.0104*cap-.0043*tendon+.0068*hollow+.0044*tuck-.0056*ridge-.0051*teardrop-.0049*bicep-.0043*wrinkles+.0031*hem)
 dz=knee*(.0022*cap+.0023*crest-.0017*tuck+.0013*wrinkles)
 # A suggestion of the deltoid attaching to the humerus. Relieve its edge
 # just above the biceps instead of making the silhouette a circular arc.
 upper=weights[:,7]+weights[:,14]
 shoulder=smooth((upper-.1)/.63)*peak(x,.265,.092)*peak(h,.431,.091)
 end=peak(h,.348,.058)*shoulder
 under=peak(h,.25,.108)*peak(x,.36,.085)*smooth((upper-.4)/.48)
 dx+=side*(-.0047*end+.0076*shoulder-.0069*under)
 dy+=(.006*shoulder-.011*end)*np.clip(y/.087,-1.,1.)-.0048*under
 dz+=.0036*shoulder
 # Fit a narrow shadow either side of the acromion and above the suit cuff.
 cuff=smooth((.284-x)/.091)*smooth((h+.285)/.105)*smooth((.59-h)/.071)
 s=side*.4
 r=(.319+.17*(x-.09)+.014*np.cos((x+.73*y)*24.+k+side))
 lines=peak(h,r,.013)-.673*peak(h,r-.019,.011)
 pulls=peak(h,.19-.57*(x-.111)-.04*s,.014)-.612*peak(h,.172-.57*(x-.111)-.04*s,.013)
 tension=front*cuff*(.78*lines+.966*pulls)*peak(x,.154,.091)
 dy-=.0054*tension
 lip=smooth((.54-h)/.12)*smooth((h-.303)/.047)*smooth((x-.158)/.045)*smooth((.228-x)/.048)*front
 tint=np.empty((len(v),3),dtype='f')
 sun=knee*(.374*cap+.185*joint+.124*crest+.075*teardrop)+.163*shoulder+.06*under
 dark=knee*(.108*hollow+.08*tuck+.073*hem+.18*peak(z,.204,.037)*sidewall)+.236*lip+.093*end
 shade=knee*(.178*ridge+.093*teardrop+.122*bicep)
 tint[:,0]=.97-.197*sun-.85*dark+.516*shade
 tint[:,1]=1.021-.792*sun-.97*dark+.426*shade
 tint[:,2]=1.062-.774*sun-1.003*dark+.318*shade
 stress=np.column_stack((1.+np.clip(.417*(wrinkles*knee+tension),-.42,.286)-dark*.314,.59*side_wt,.5+.462*np.clip(wrinkles*knee+tension,-1.,1.)))
 pat=np.column_stack((.881*knee+.959*shoulder+.732*under,.35+.493*sun,np.clip(dark+sun,0,1)))
 return np.column_stack((dx,dy,dz)).astype('f')*scale,tint,stress.astype('f'),pat.astype('f')
def brush(m,k,skin,marks):
 t=m.node_tree
 x=max(n.location.x for n in t.nodes)+920
 label='At the knee • '+str(k) if skin else 'Under tension • '+str(k)
 attr=node(t,'ShaderNodeAttribute',x-1186,-1788,attribute_name=label)
 mask=node(t,'ShaderNodeAttribute',x-1183,-1964,attribute_name='At the shoulder • '+str(k))
 level=weight(t,marks,x-1280,-1597)
 if skin:
  xyz=node(t,'ShaderNodeTexCoord',x-1434,-2747).outputs['Generated']
  uv=vec(t,'MULTIPLY',xyz,(1.17,.49,1.73),x-1213,-2756)
  n=noise(t,uv,35.31,3.71,.66,x-1003,-2676)
  m=noise(t,uv,146.67,1.74,.63,x-1003,-3038)
  value=calc(t,'MULTIPLY_ADD',n,.68,calc(t,'MULTIPLY',m,.32,x=x-811,y=-2940),x=x-616,y=-2798)
  accent=ramp(t,value,[(.25,(.871,.76,.723)),(.48,(.958,.973,.967)),(.629,(1.014,1.043,1.064)),(.787,(1.027,1.11,1.14))],x-402,-2771,'B_SPLINE')
  albedo=rgb(t,'MULTIPLY',attr.outputs['Vector'],accent,1.,x-112,-1855)
  channels=node(t,'ShaderNodeSeparateXYZ',x-913,-2070)
  connect(t,channels,0,mask.outputs['Vector'])
  patch=channels.outputs[0]
  strength=calc(t,'MULTIPLY_ADD',patch,.73,.168,x=x-687,y=-2319)
  on=calc(t,'MULTIPLY',strength,level,x=x-411,y=-2374)
  # Break up the long smooth reflection on the lower leg and cap on the shoulder.
  matt=ramp(t,value,[(.206,.021),(.361,.091),(.532,.572),(.69,.873),(.92,.757)],x-188,-2392,'EASE')
  amt=calc(t,'MULTIPLY',matt,on,x=x+53,y=-2338)
 else:
  channels=node(t,'ShaderNodeSeparateXYZ',x-693,-1810)
  connect(t,channels,0,attr.outputs['Vector'])
  albedo=channels.outputs[0]
  amount=channels.outputs[2]
 for j,b in enumerate([n for n in list(t.nodes) if n.type=='BSDF_PRINCIPLED']):
  y=391-1872*j
  b.location=(x+1003,y)
  al=current(b.inputs['Base Color'])
  connect(t,b,'Base Color',rgb(t,'MULTIPLY',al,albedo,level,x+197,y))
  sock=b.inputs['Normal']
  old=current(sock) if sock.is_linked else None
  if skin:
   for ii,(key,factor) in enumerate([('Coat Weight',-.82),('Specular IOR Level',-.516)]):
    src=current(b.inputs[key])
    gain=calc(t,'MULTIPLY_ADD',amt,factor,1.,x=x+104,y=y-393-214*ii)
    connect(t,b,key,calc(t,'MULTIPLY',src,gain,x=x+337,y=y-395-214*ii))
   src=current(b.inputs['Roughness'])
   connect(t,b,'Roughness',calc(t,'MULTIPLY_ADD',amt,.191,src,x=x+461,y=y-827))
   relief=bump(t,m,.00214,calc(t,'MULTIPLY',on,.37,x=x+154,y=y-1299),x+483,y-1252,old)
  else:
   relief=bump(t,amount,.0098,calc(t,'MULTIPLY',level,.818,x=x+154,y=y-853),x+483,y-757,old)
  connect(t,b,'Normal',relief)
 for n in t.nodes:
  if n.type=='MIX_SHADER':n.location.x=x+1421
  if n.type=='OUTPUT_MATERIAL':n.location.x=x+1673
def support(sc,k,marks):
 o=actor(sc,k);trim=sc.objects['Sea bathing • '+str(k)]
 desc=company()[k]
 q=np.load(P/'people'/(desc['key']+'.npz'))
 slots=list(q['materials'])
 for h,label,data in [(o,'figure',q),(trim,'stitches',np.load(P/'close'/('detail%d.npz'%k)))]:
  delta,tint,stress,pat=sculpt(data['v'],q['sk'],data['w'],k)
  assert len(delta)==len(h.data.vertices),(k,h.name,len(delta))
  assert np.max(abs(delta))<.026
  morph(h,delta,'Seated weight • '+label+' '+str(k),'Knees '+str(k),marks)
  if h==o:
   for title,v in [('At the knee • ',tint),('Under tension • ',stress),('At the shoulder • ',pat)]:
    fill(o,title+str(k),v)
 for slot in ('skin','cloth','logo','piping'):
  if slot not in slots:continue
  binding=o.material_slots[slots.index(slot)]
  mat=binding.material
  if binding.link!='OBJECT':
   binding.link='OBJECT';binding.material=mat
  if mat.users>1:
   mat=mat.copy();mat.name='Perched above the pool • '+slot+' '+str(k)
   binding.material=mat
  brush(mat,k,slot=='skin',marks)
 return k
def apply(sc,people=(445,546)):
 stamps={445:[(1.,0.),(517.,0.),(537.,.986),(549.,.891),(561.,.837),(576.,.991),(588.,.904),(601.,1.),(620.,0.),(1440.,0.)],
         546:[(1.,0.),(517.,0.),(549.,.814),(573.,.951),(588.,.912),(606.,.803),(624.,1.),(648.,.84),(664.,0.),(1440.,0.)]}
 return [support(sc,k,stamps[k]) for k in people]
