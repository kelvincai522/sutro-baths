"""Runnels at the seven toboggans. The crown at the foot of each jet lives on the
moving sea mesh, so the same highlights roll into the pool when a rider passes."""
from surface import *
from splash import point_attr,named
def show(t,x,y,flag=True):
 a=node(t,'ShaderNodeValue',x,y)
 a.label='Beyond the plunge'
 for k,v in [(1,0.),(451,0.),(452 if flag else 483,1.),(1440,1.)]:
  a.outputs[0].default_value=v
  a.outputs[0].keyframe_insert(data_path='default_value',frame=k,group='The slides')
 return a
def slip():
 m,t=mat('Water • spindrift at the slide','#dcecf8')
 lay=node(t,'ShaderNodeLayerWeight',-1174,-186)
 connect(t,lay,'Blend',.418)
 q=ramp(t,lay.outputs['Facing'],[(.03,.213),(.43,.347),(.697,.557),(.852,.614),(1.,.829)],-929,-17)
 tr=color_shader(t,'Transparent',(.974,.993,.998),-354,199)
 fb=bsdf(t,(.69,.833,.882),.173,coat=.165,emit=(.749,.907,1.),power=.202,x=-354,y=-110)
 connect(t,fb,'Transmission Weight',.537);connect(t,fb,'IOR',1.334)
 a=mix(t,q,tr,fb,26,268)
 lp=node(t,'ShaderNodeLightPath',-109,675)
 finish(t,mix(t,lp.outputs['Is Shadow Ray'],a,tr,373,332),x=680)
 m.cycles.emission_sampling='NONE'
 return m
def seeds():
 ob=bpy.data.objects['Spray • cast water from hands, kicks and slide lips']
 c=np.load(ROOT/'geometry'/'ballistic.npy')
 assert len(c)==len(ob.data.vertices)
 radius=np.empty(len(c),'f');ob.data.attributes['Radius at lip'].data.foreach_get('value',radius)
 assert np.max(np.abs(c[:,6]-radius))<1.e-6
 active=c[:,9]>0;flow=c[:,2]>.109
 rp=np.random.default_rng(41402020).random(len(c)).astype('f')
 scale=np.where(flow,.562+.541*rp,.457+.491*rp)
 scale*=np.clip(1.17-c[:,6]*36.26,.702,1.22)
 point_attr(ob,'Capillary',np.where(active,scale-1.,0.))
 # Point clouds in Cycles use one material per cloud. Keep the existing
 # ballistic group intact for strokes and separate the cyclic lips, so
 # selecting another material never changes the swimmer spray.
 original=ob.modifiers[0].node_group
 newer=ob.copy()
 newer.name='Running water • seven falls'
 ob.users_collection[0].objects.link(newer)
 t=original.copy();t.name='The seven slides • spindrift'
 newer.modifiers[0].node_group=t
 p0=next(n for n in original.nodes if n.type=='MESH_TO_POINTS')
 active0=p0.inputs['Selection'].links[0].from_socket
 tm=next(n for n in original.nodes if n.bl_idname=='GeometryNodeInputSceneTime')
 enable=calc(original,'GREATER_THAN',tm.outputs['Frame'],451.5,x=-1821,y=-679)
 cyclic0=calc(original,'GREATER_THAN',named(original,'Cycle',-1718,-964),0.,x=-1431,y=-963)
 drop=calc(original,'MULTIPLY',enable,cyclic0,x=-1141,y=-771)
 keep=calc(original,'SUBTRACT',1.,drop,x=-868,y=-657)
 selected0=calc(original,'MULTIPLY',active0,keep,x=-273,y=967)
 connect(original,p0,'Selection',selected0)
 p=next(n for n in t.nodes if n.type=='MESH_TO_POINTS')
 active1=p.inputs['Selection'].links[0].from_socket
 cyclic=calc(t,'GREATER_THAN',named(t,'Cycle',-1607,-929),0.,x=-1334,y=-959)
 select1=calc(t,'MULTIPLY',active1,cyclic,x=-274,y=963)
 connect(t,p,'Selection',select1)
 r=p.inputs['Radius'].links[0].from_socket
 k=named(t,'Capillary',-905,-951)
 change=calc(t,'ADD',k,1.,x=-636,y=-932)
 result=calc(t,'MULTIPLY',r,change,x=-347,y=-927)
 connect(t,p,'Radius',result)
 sm=next(n for n in t.nodes if n.bl_idname=='GeometryNodeSetMaterial')
 mat=slip()
 connect(t,sm,'Material',mat)
 from clockstyle import detail_times
 detail_times(newer,start=452)
 newer['Detail']='The spray from the seven running chutes follows gravity and cast velocities. Its seed vertices are shared with bather spray.'
 return int((c[:,9]>0).sum())

def contact():
 ob=bpy.data.objects['Seawater • capillary ripples and gravity waves']
 me=ob.data
 q=me.shape_keys.key_blocks[0].data
 pts=np.empty((len(q),3),'f')
 q.foreach_get('co',pts.ravel())
 state=np.zeros(len(pts),'f')
 turbulence=state.copy()
 for j,(x,y,z,a,L) in enumerate(SLIDES):
  dx=pts[:,0]-x;dy=pts[:,1]-y;w=.412 if j<2 else .354
  longitudinal=dx*cos(a)+dy*sin(a)-L
  cross=-dx*sin(a)+dy*cos(a)
  ii=np.nonzero((longitudinal>.218)&(longitudinal<2.3)&(abs(cross)<1.16)&(pts[:,2]>-.1))[0]
  u=longitudinal[ii];v=cross[ii]
  # The arcs from 16 cm above the water return to the pool at 58–86 cm.
  shift=.796+.026*np.sin(16*v+2.52*j)+.014*np.sin(47*v+21.4*j)
  along=np.exp(-((u-shift)/np.where(u<shift,.154,.286))**2)
  margin=np.clip((w+.096-abs(v))/.142,0.,1.)
  wash=along*margin*.597+.213*np.exp(-((u-1.036)/.454)**2-(v/(w+.091))**4)
  state[ii]=wash
  turbulence[ii]=np.exp(-((u-.976)/.587)**2-(v/(w+.174))**4)
 point_attr(ob,'Breaker',state)
 point_attr(ob,'Jet chop',turbulence)
 t=ob.material_slots[0].material.node_tree
 g=next(n for n in t.nodes if n.type=='NEW_GEOMETRY')
 a=noise(t,g.outputs['Position'],15.47,3.396,.652,-3114,-1424,w=0.)
 prop_time(a.inputs['W'],.526,183.072)
 n=show(t,-3104,-1939,False)
 contrast=calc(t,'MULTIPLY_ADD',a,1.947,.0139,x=-2702,y=-1603)
 fac=calc(t,'MULTIPLY',n,contrast,x=-2387,y=-1594)
 for j,(old,new) in enumerate([('wash','Breaker'),('chop','Jet chop')]):
  base=next(n for n in t.nodes if n.type=='ATTRIBUTE' and n.attribute_name==old)
  origin=base.outputs['Fac'];edges=[x.to_socket for x in origin.links]
  assert len(edges)>0
  y=-737 if not j else 277
  add=node(t,'ShaderNodeAttribute',-2502,y,attribute_name=new)
  value=calc(t,'MULTIPLY',add.outputs['Fac'],fac,x=-2246,y=y)
  current=calc(t,'MAXIMUM',value,origin,x=-1934,y=y)
  for edge in edges:t.links.new(current,edge)
 me.update()
 return int((state>.01).sum())
def renew(sc):
 print("Sheet mesh vertices",veil(),flush=True)
 print('Slide lips, droplet seeds',seeds(),flush=True)
 print('Impact bubbles, degree of aeration',contact(),flush=True)
 sc.frame_set(1);bpy.context.view_layer.update()
def veil():
 # A thin nearly transparent sheet hangs between the faster strands. Wind and
 # ripple fronts open short-lived gaps in this film at the acceleration zone.
 m,t=mat('Chute • stretched water','#b0d6db')
 p=node(t,'ShaderNodeTexCoord',-2167,551).outputs['UV']
 uv=node(t,'ShaderNodeSeparateXYZ',-1904,821);connect(t,uv,0,p)
 v=vec(t,'MULTIPLY',p,(.677,2.84,1),-1927,379)
 flow=node(t,'ShaderNodeVectorMath',-1712,354,operation='ADD')
 connect(t,flow,0,v)
 prop_time(flow.inputs[1],(.37,.02,.0),(-141.323,-1.409,0.))
 swirl=noise(t,flow,6.85,3.32,.539,-1499,146)
 small=noise(t,flow,26.415,2.67,.575,-1499,-296)
 edge=calc(t,'MULTIPLY_ADD',uv.outputs['X'],-.294,.281,x=-1484,y=863)
 d=calc(t,'ADD',swirl,edge,x=-1181,y=695)
 air=ramp(t,d,[(.13,0.),(.416,.173),(.469,.587),(.657,.858),(.85,.946)],-964,819)
 foam=ramp(t,d,[(.117,.0),(.397,.03),(.491,.088),(.639,.223),(.922,.086)],-909,-763)
 n0=bump(t,small,.0034,.476,-1088,-277)
 n=bump(t,swirl,.0127,.59,-823,-52,n0)
 tr=color_shader(t,'Transparent',(.993,.998,1.),-455,454)
 gl=color_shader(t,'Glass',(.976,.993,.994),-463,94)
 connect(t,gl,'Normal',n);connect(t,gl,'IOR',1.334);connect(t,gl,'Roughness',.067)
 white=bsdf(t,(.643,.819,.852),.284,.0,n,.211,emit=(.623,.864,.921),power=.195,x=-393,y=-315)
 connect(t,white,'Transmission Weight',.268)
 sheet=mix(t,foam,gl,white,-64,-14)
 main=mix(t,air,tr,sheet,278,126)
 lp=node(t,'ShaderNodeLightPath',67,694)
 finish(t,mix(t,lp.outputs['Is Shadow Ray'],main,tr,568,222),x=832)
 m.cycles.emission_sampling='NONE'
 b=B('Running water • yielding crests',SEA,True)
 phases=[];strength=[]
 for j,(x,y,z,ang,L) in enumerate(SLIDES):
  w=.417 if j<2 else .363
  with b.at((x,y,0),ang):
   pts=[];uv=[]
   for r in np.linspace(-.002,1.126,44):
    row=[];tx=[]
    for q in np.linspace(-w,w,81):
     v=3.78+.216*cos(30*q+j)+.355*sin(62.1*q+.917*j)
     fall=r/v
     lateral=q*(1+.137*fall)+.00224*sin(30*r+51.62*q)
     h=.155-.075*fall-4.905*fall*fall+.00273*sin(65*q+7*r)+.00364*cos(113*q+31*r)+.0141*min(r,.3)*cos(123*q-19*r)
     row.append((L+r,lateral,h))
     tx.append((r,q))
     phases.append((11.81*r+28*q+.514*j,21.3*r-44.7*q-1.733*j))
     strength.append(min(1.,r*3.58))
    pts.append(row);uv.append(tx)
   b.grid(pts,m,True,uv,True)
 ob=b.finish()
 ob.shape_key_add(name='Mean flow');keys=ob.data.shape_keys
 from rivulets import bpy_mesh
 from clockstyle import detail_times
 current=bpy_mesh(ob)
 phi=np.asarray(phases)
 fr=np.arange(1,1444)
 for k in range(4):
  key=ob.shape_key_add(name=['Long crest','Long trough','Riffle','Lace'][k],from_mix=False)
  key.slider_min=-1.
  v=current.copy()
  flutter=np.asarray(strength)*[.0074,.0074,.0042,.0042][k]
  phase=phi[:,k//2]-(pi*.5)*(k%2)
  v[:,2]+=flutter*np.cos(phase)
  v[:,1]+=flutter*.614*np.sin(phase)
  key.data.foreach_set('co',v.ravel())
  animate(keys,'key_blocks["'+key.name+'"].value',fr,np.cos((fr-1)*[.741,.741,1.244,1.244][k]-pi*.5*(k%2)))
 detail_times(ob,start=452)
 keys.animation_data.action.name='The seven slides • water under tension'
 return len(ob.data.vertices)
