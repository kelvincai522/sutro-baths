"""Gentle changes in facial musculature, volume and color near the clock. Preserves the camera and blocking."""
from finishes import *
from splash import start_nodes,output,axes
from reactionpass import Actor
from wetwool import fill
from performance import reduce_keys
import json
P=ROOT/'geometry'/'close'
def ease(x):
 t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
def values(rig,k,win):
 actor=Actor(rig)
 f0,f1,f2=win
 fr=np.r_[1.,np.arange(f0,f2+1),1440.]
 w=ease((fr-f0)/(f1-f0))
 # Measure the movement in the axes of the skull. Pre-bake the curves for portability.
 def axis(name,n=0):
  c=actor.channel(name)
  return np.asarray([c.get(float(f)).to_euler()[n] for f in fr])*57.2957795
 gape=axis('Jaw')
 sight=-.5*(axis('Eye.L')+axis('Eye.R'))
 closing=ease(axis('Lids upper')/24.7)
 shift=fr*.59+k*42.8
 speech=ease((gape-.023)/5.)
 after=speech*.67+np.roll(speech,1)*.33
 vowels=.587*np.cos(shift)+.36*np.sin(shift*.589)+.45*np.cos(shift*1.684)
 roundlip=.576*after*vowels+.373*(np.roll(speech,1)-np.roll(speech,-1))+.061*np.sin(shift*.413)
 # No discontinuity when the subject is far away again.
 mask=ease((f2-fr)/27.)
 return fr,np.column_stack((w,w*after*mask,w*(1.-closing)*np.clip(sight/10.,-1.,1.)*mask,w*roundlip*mask))
def setvalue(t,val,label,fr,row):
 val.label=label
 ix=reduce_keys(fr,row.reshape(-1,1),.00046)
 prop=val.outputs[0].path_from_id('default_value')
 animate(t,prop,fr[ix],row[ix])
 return val.outputs[0]
def anatomy(t,src,k,fr,weights):
 # The same vector deformation is shared by skin and trim from bind pose through blinks and speech.
 xyz=None
 for i,tag in enumerate(('Person','Diction','Eyelids','Lip round')):
  y=342-i*528
  attr=node(t,'GeometryNodeInputNamedAttribute',-1372,y,data_type='FLOAT_VECTOR')
  connect(t,attr,'Name',tag+' '+str(k))
  s=setvalue(t,node(t,'ShaderNodeValue',-1372,y-268),tag,fr,weights[:,i])
  delta=vec(t,'SCALE',attr,s,-1068,y)
  xyz=delta if xyz is None else vec(t,'ADD',xyz,delta,-901+223*(i-1),428-i*236)
 p=node(t,'GeometryNodeSetPosition',-168,758)
 connect(t,p,0,src);connect(t,p,'Offset',xyz)
 output(t,p,91,898)
 t.animation_data.action.name='The gallery • cheeks and lips '+str(k)
def bind(k,obj,trim,fr,weights):
 t,geo=start_nodes('Portrait modeling • '+str(k))
 anatomy(t,geo,k,fr,weights)
 with np.load(P/('profile%d.npz'%k)) as d:
  for prefix,o in (('p',obj),('x',trim)):
   for name in d:
    if name[0]!=prefix:continue
    fill(o,name[1:]+' '+str(k),d[name])
   mod=o.modifiers.new('Portrait modeling','NODES');mod.node_group=t
   o.modifiers.move(len(o.modifiers)-1,0)
def active(t,win,x,y):
 val=node(t,'ShaderNodeValue',x,y)
 a,b,c=win
 return setvalue(t,val,'Coming into view',np.asarray([1.,a,b,1440.]),np.asarray([0.,0.,1.,1.]))
def cornea(obj,k,slots,win):
 slot=obj.material_slots[slots.index('eye')]
 assert slot.link=='OBJECT'
 m=slot.material.copy();slot.material=m;m.name='Windowlight • cornea '+str(k)
 t=m.node_tree
 b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
 b.location.x+=649
 next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL').location.x+=649
 w=active(t,win,-1369,581)
 source=b.inputs['Base Color'].links[0].from_socket
 # Clear coating for the tear film, slight warmth of the sclera around a variably tinted iris.
 val=node(t,'ShaderNodeRGBToBW',-444,-184);connect(t,val,0,source)
 iris=ramp(t,val,[(.014,(0.,0.,0.)),(.063,(.491,.491,.491)),(.134,(.814,.814,.814)),(.319,(0.,0.,0.))],-201,-189,'B_SPLINE')
 color=[(.061,.082,.117),(.109,.075,.034),(.172,.182,.177),(.09,.153,.12),(.043,.026,.018),(.053,.087,.069),(.087,.051,.029)][(k*43+19)%7]
 tone=rgb(t,'MIX',source,color,iris,131,198)
 tone=rgb(t,'MULTIPLY',tone,(.937,.932,.946),1.,329,198)
 surface=rgb(t,'MIX',source,tone,w,567,201)
 connect(t,b,'Base Color',surface)
 connect(t,b,'Roughness',calc(t,'MULTIPLY_ADD',w,-.121,b.inputs['Roughness'].default_value,x=222,y=-148))
 connect(t,b,'Coat Weight',calc(t,'MULTIPLY',w,.731,x=237,y=-413))
 connect(t,b,'Coat Roughness',.058);connect(t,b,'Coat IOR',1.376)
 connect(t,b,'Subsurface Weight',calc(t,'MULTIPLY',w,.125,x=5,y=-626))
 connect(t,b,'Subsurface Scale',.00073)
 t.animation_data.action.name=m.name
def sheen(obj,k,slots,win,day):
 slot=obj.material_slots[slots.index('skin')]
 m=slot.material
 assert m.users==1,(m.name,m.users)
 t=m.node_tree
 bs=[b for b in t.nodes if b.type=='BSDF_PRINCIPLED']
 assert len(bs)>0
 b=bs[0]
 att=node(t,'ShaderNodeAttribute',-1723,-2326,attribute_name='Mantle '+str(k))
 v=node(t,'ShaderNodeAttribute',-1736,-2713,attribute_name='Flushing '+str(k))
 shine,fade,zone=axes(t,v.outputs['Vector'],-1464,-2792)
 w=active(t,win,-1735,-3028)
 # Render the existing specular layers with the additional oil-film and fine relief masks.
 for j,b in enumerate(bs):
  mid=b.location.x;bt=b.location.y
  for d in t.nodes:
   if d.location.x>=mid and d.type in ('OUTPUT_MATERIAL','MIX_SHADER','BSDF_PRINCIPLED'):d.location.x+=1300.
  color=b.inputs['Base Color'].links[0].from_socket
  old=b.inputs['Roughness'].links[0].from_socket if b.inputs['Roughness'].links else b.inputs['Roughness'].default_value
  n=b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
  tone=rgb(t,'MULTIPLY',color,att.outputs['Vector'],w,mid+417,bt+176)
  connect(t,b,'Base Color',tone)
  rough=calc(t,'MULTIPLY_ADD',shine,-.234,fade,x=mid+201,y=bt-227)
  connect(t,b,'Roughness',calc(t,'MULTIPLY_ADD',w,rough,old,x=mid+495,y=bt-258))
  if day:
   # Shadows around the nose and chin are supplemented by the cooler light of the pool.
   q=calc(t,'MULTIPLY_ADD',zone,.033,.017,x=-1026,y=-2953)
   env=calc(t,'MULTIPLY',q,w,x=mid+471,y=bt-675)
   glow=rgb(t,'MULTIPLY',tone,(.63,.79,1.),1.,mid+178,bt-532)
   connect(t,b,'Emission Color',glow);connect(t,b,'Emission Strength',env)
   m.cycles.emission_sampling='NONE'
   connect(t,b,'Subsurface Weight',calc(t,'MULTIPLY_ADD',w,.066,b.inputs['Subsurface Weight'].default_value,x=mid+711,y=bt-118))
   connect(t,b,'Coat Weight',calc(t,'MULTIPLY_ADD',shine,.158,.012,x=mid+441,y=bt-913) if False else calc(t,'MULTIPLY_ADD',calc(t,'MULTIPLY',shine,w,x=mid+193,y=bt-907),.167,b.inputs['Coat Weight'].default_value,x=mid+731,y=bt-762))
   connect(t,b,'Coat Roughness',.152);connect(t,b,'Coat IOR',1.441)
 t.animation_data.action.name=m.name+' • reflected daylight'
def apply(sc,some=()):
 total=[]
 for catalog,prefix,day in [('silver','North gallery • dress details ',True),('extras','Sea bathing • ',False),('sundry','Sea bathing • ',False),('ribbon','Bathers at the rail • ',False)]:
  for label,rec in json.loads((P/(catalog+'.json')).read_text()).items():
   k=int(label)
   if some and k not in some:continue
   if not (P/('profile%d.npz'%k)).exists():continue
   obj=sc.objects[rec['name']]
   trim=sc.objects[prefix+label]
   win=(746,814,1111) if day else ((727,766,968) if k in [556,557,558,559,560,579,580,581,582,583,584] else (903,1027,1439))
   with np.load(ROOT/'geometry'/'people'/(rec['key']+'.npz')) as read:slots=list(read['materials'])
   fr,amp=values(obj.parent,k,win)
   bind(k,obj,trim,fr,amp)
   cornea(obj,k,slots,win)
   sheen(obj,k,slots,win,day)
   total.append(k)
   print('Profile',k,fr[0],len(fr),'jaw, gaze, lips',amp.min(0).round(3),amp.max(0).round(3),flush=True)
 sc.frame_set(1);bpy.context.view_layer.update()
 print('Gallery and pool',len(total),'portraits',flush=True)
 return total
