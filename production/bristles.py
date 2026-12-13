"""The tips of the feather vanes lag behind the hat when its wearer nods.
The additional geometry is part of the same hat and bound to the same head.
"""
from pathlib import Path
import math,json,bpy,bmesh
import numpy as np
from countenance import P,MODELS,mask
from humidity import _points
from finishes import node,connect,calc,vec
from wetwool import fill
from upstairs import AIR,CUT,DETAIL,MOD
from reply import glide
from splash import start_nodes,output
SS=json.loads((P/'silver.json').read_text())
TITLE='Plumes on the gallery'
ACTIVE=[(850.,0.),(865.,1.),(1126.,1.),(1147.,0.)]
FLEX={138:[(850,0.),(868,-.27),(885,.185),(910,.28),(932,-.183),(945,.09),(951,.458),(958,-.149),(963,.056),(971,.17),(975,-.14),(978,.924),(982,-.744),(986,.491),(991,-.147),(994,.42),(999,-.17),(1003,.54),(1009,-.663),(1014,.289),(1020,-.13),(1037,.147),(1052,-.229),(1071,.112),(1099,-.079),(1129,.11),(1148,.0)],
 141:[(850,0.),(874,-.186),(901,.17),(928,-.25),(951,.0),(956,.45),(961,-.25),(965,.368),(974,.12),(982,-.17),(986,.36),(991,-.42),(998,.382),(1002,-.22),(1006,.875),(1011,-.873),(1016,.42),(1020,-.245),(1026,.27),(1034,-.43),(1043,.314),(1051,-.142),(1069,.244),(1081,-.159),(1104,.097),(1132,-.12),(1148,.0)]}
KEYS=['Feather • outline','Feather • bend','Feather • aftertone']
def motion(k):
 n,g=start_nodes(TITLE+' • '+str(k))
 acc=None
 for i,(tag,points) in enumerate(zip(KEYS,[ACTIVE,FLEX[k],[(t+1.71,v) for t,v in FLEX[k]]])):
  w=glide(n,node(n,'ShaderNodeValue',-1187,15-i*524),points)
  v=node(n,'GeometryNodeInputNamedAttribute',-1187,286-i*524,data_type='FLOAT_VECTOR')
  connect(n,v,'Name',tag)
  a=vec(n,'SCALE',v,w,-926,212-i*530)
  acc=a if acc is None else vec(n,'ADD',acc,a,-641+208*(i-1),235-241*i)
 q=node(n,'GeometryNodeSetPosition',-172,790);connect(n,q,'Geometry',g);connect(n,q,'Offset',acc)
 output(n,q,96,807)
 n.animation_data.action.name=TITLE+' • '+str(k)
 return n
def frame(k,src,air):
 # The outer tips bend under gravity. A lighter, delayed roll follows the bend.
 if k==138:return (np.array([-.0023,.0063,-.0086]),np.array([-.007,.007,-.0138]),np.array([.009,.003,.0053]))
 return (np.array([.0023,.0043,-.0051]),np.array([.006,.004,-.0106]),np.array([-.007,.002,.0039]))
def getvec(m,name):
 d=np.empty((len(m.vertices),3),'f')
 m.attributes[name].data.foreach_get('vector',d.ravel())
 return d
def sample(q,t):
 a=np.clip(t,0.,1.)*20.
 l=np.minimum(a.astype(int),19)
 return q[l]+(a-l)[...,None]*(q[l+1]-q[l])
def pump(o,n,values):
 assert o.modifiers.get(TITLE) is None
 for tag,d in zip(KEYS,values):fill(o,tag,np.float32(d))
 arm=next(j for j,m in enumerate(o.modifiers) if m.type=='ARMATURE')
 m=o.modifiers.new(TITLE,'NODES');m.node_group=n
 o.modifiers.move(len(o.modifiers)-1,arm)
 o.data.update();o.update_tag()
def plumes(k,body,trim):
 rng=np.random.default_rng(35141+k*143)
 u=rng.uniform
 with np.load(MODELS/(SS[str(k)]['key']+'.npz')) as q:
  stop=int(mask(q,'hairbase').min())
 wings=2 if k==138 else 1
 assert trim.modifiers[MOD].node_group==body.modifiers[MOD].node_group
 start=stop-wings*231
 active=_points(body.data).astype('d')+getvec(body.data,CUT)
 air=getvec(body.data,AIR)
 old=_points(trim.data).copy()
 assert trim.data.users==1 and trim.parent==body.parent
 assert not trim.data.has_custom_normals
 nold=len(old)
 residues=[np.zeros_like(active) for _ in KEYS]
 outline,bend,echo=frame(k,active,air)
 vertex=[];surfaces=[];materials=[];shift=[];idle=[];bendiness=[];rolling=[]
 slots=[j for j,slot in enumerate(trim.material_slots) if slot.material.name.startswith('Atelier • Silk ribbon')]
 assert len(slots)>=3
 # Widths are small clusters of barbs. Staggering their last points breaks up
 # the solid ribbon silhouette when the faint green feather crosses the wall.
 for plume in range(wings):
  top=start+231*plume
  first=active[top:top+105].reshape(21,5,3).mean(axis=1)
  side=active[top+105:top+231].reshape(2,21,3,3)
  wind=air[top:top+105].reshape(21,5,3).mean(axis=1)
  strength=1.-.18*plume
  t=np.linspace(0.,1.,21)[:,None]
  for j,d in enumerate((outline,bend,echo)):
   dy=t**(2.1 if j!=2 else 3.)*d*strength
   residues[j][top:top+105]=np.repeat(dy,5,axis=0)
   residues[j][top+105:top+231]=np.tile(np.repeat(dy,3,axis=0),(2,1))
  # Narrow the previously continuous vanes behind the overlapping barbs.
  for r in range(2):
   face0=top+105+r*63
   residues[0][face0:face0+63]+=(.27*(first[:,None,:]-side[r])).reshape(-1,3)
  for r in range(2):
   outer=side[r,:,2]
   orient=(-1 if r==0 else 1)
   for j in range(76):
    tt=(j+.45+u(-.29,.29))/76
    p=np.linspace(0.,1.,8)
    a=(tt+.87*p*(1.-tt)*u(.14,.292)+p**1.47*u(.014,.062)*(1.-tt)**.36)
    a+=u(-.016,.022)*np.sin(np.pi*p)
    here=sample(first,a)
    edge=sample(outer,a)
    around=(edge-here)
    away=u(.86,1.36)+.16*np.sin(j*.612+.56*plume)
    if j%13==7:away+=u(.216,.51)
    f0=math.sin(tt*math.pi)**.46
    if j%21==5:away*=.41
    lead=sample(first,a+.02)-sample(first,a-.02)
    lead/=np.maximum(.0001,np.linalg.norm(lead,axis=-1,keepdims=True))
    root=sample(first,np.asarray(tt))
    tuft=here+around*away*p[:,None]**.893
    tip=np.array([u(-.005,.004),u(-.006,.008),u(-.009,.0058)])
    tuft+=p[:,None]**2.5*(tip+np.array([orient*.0024,.008,-.013]))*f0
    tuft+=p[:,None]**1.7*strength*f0*(.004*np.sin(19.*a+tt*2.))[:,None]*np.array([1.,.41,-.59])
    tuft+=np.sin(np.pi*p[:,None])*np.array([u(-.001,.002),.0004,.0017])*(1.+.23*np.sin(j))
    # Broader overlapping barb bases, then a fine separated point.
    half=u(.00072,.00154)*(.251+.802*np.sin(np.pi*(.09+.912*p)).clip(.0)**.684)*(1.-.73*p**3)
    half[-1]=.000046
    vv=tuft[:,None,:]+lead[:,None,:]*half[:,None,None]*np.array([-1.,1.])[None,:,None]
    n=len(vertex)
    roots=np.broadcast_to(root,vv.shape).copy()
    vertex.extend(roots.reshape(-1,3))
    init=(vv-roots)+a[:,None,None]**2.1*outline*strength
    idle.extend(np.repeat(sample(wind,a),2,axis=0))
    shift.extend(init.reshape(-1,3))
    bendiness.extend(np.repeat(a[:,None]**2.1*bend*strength,2,axis=0))
    second=a[:,None]**3*echo*strength+(p[:,None]**2.86)*np.array([orient*.0021,.0007,.0027])*f0
    rolling.extend(np.repeat(second,2,axis=0))
    mat=slots[int(rng.choice([0,1,2],p=(.52,.187,.293)))]
    for seg in range(7):
     idx=n+seg*2
     surfaces.append((idx,idx+1,idx+3,idx+2))
     materials.append(mat)
 m=trim.data
 ta=getvec(m,AIR)
 preserved=getvec(m,'Fitting '+str(k))
 # Keep the existing trim and all its named attributes. The new feathers
 # use its head weights, wind channel and existing piece-dyed silks.
 bm=bmesh.new();bm.from_mesh(m)
 new=[bm.verts.new(v) for v in vertex]
 for f,mat in zip(surfaces,materials):
  quad=bm.faces.new([new[j] for j in f]);quad.material_index=mat;quad.smooth=True
 bm.to_mesh(m);bm.free();m.update()
 assert np.max(abs(_points(m)[:nold]-old))<.000001
 assert np.max(abs(getvec(m,'Fitting '+str(k))[:nold]-preserved))<.000001
 assert len(old)+len(vertex)==len(m.vertices)
 group=trim.vertex_groups['Head']
 group.add(list(range(nold,len(m.vertices))),1.,'REPLACE')
 m.attributes[AIR].data.foreach_set('vector',np.ascontiguousarray(np.vstack((ta,idle)),'f').ravel())
 extra=[np.vstack((np.zeros_like(old),z)) for z in (shift,bendiness,rolling)]
 g=motion(k)
 pump(body,g,residues);pump(trim,g,extra)
 trim['Fine feather strands']=wings*152
 return len(vertex),len(surfaces)
def felt(sc):
 rec=SS['142']
 o=sc.objects[rec['name']]
 with np.load(MODELS/(rec['key']+'.npz')) as q:
  idx=list(q['materials']).index('hat')
 slot=o.material_slots[idx]
 assert slot.link=='OBJECT'
 m=slot.material.copy();slot.material=m;m.name='Fur felt • bowler by the palms'
 t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
 action=t.animation_data.action if t.animation_data else None
 if action is not None:t.animation_data.action=action.copy()
 x,y=b.location.x,b.location.y
 b.location.x+=598
 weight=glide(t,node(t,'ShaderNodeValue',x-815,y-2718),ACTIVE)
 for j,(name,v) in enumerate([('Coat Weight',.017),('Sheen Weight',.176),('Roughness',.589),('Specular IOR Level',.239)]):
  socket=b.inputs[name]
  prev=socket.links[0].from_socket if socket.is_linked else socket.default_value
  f=calc(t,'SUBTRACT',v,prev,x=x-563,y=y-1922-362*j)
  new=calc(t,'MULTIPLY_ADD',f,weight,prev,x=x-299,y=y-1922-362*j)
  connect(t,b,socket,new)
 t.animation_data.action.name='Felt under the skylights'
 return m.name
def apply(sc):
 r={}
 for k in [138,141]:
  r[k]=plumes(k,sc.objects[SS[str(k)]['name']],sc.objects[DETAIL+str(k)])
 r[142]=felt(sc)
 return r
def verify(sc):
 result={}
 for k in [138,141]:
  body=sc.objects[SS[str(k)]['name']]
  trim=sc.objects[DETAIL+str(k)]
  g=body.modifiers[TITLE].node_group
  assert trim.modifiers[TITLE].node_group==g
  assert all(abs(c.evaluate(t))<1e-7 for c in g.animation_data.action.fcurves for t in (1.,847.73,848.15,1151.73,1152.,1440.))
  assert trim['Fine feather strands']==(304 if k==138 else 152)
  result[k]=(len(trim.data.vertices),len(trim.data.polygons))
 assert any(m.material.name.startswith('Fur felt •') for m in sc.objects[SS['142']['name']].material_slots)
 return result
