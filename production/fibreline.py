"""Trimmer around his temples and a hand-combed moustache that follows his mouth."""
from pathlib import Path
import bpy,bmesh,json,numpy as np
from finishes import node,connect,calc,vec,basic
from splash import start_nodes,output
from countenance import mask,MODELS,P
from reply import glide
from wetwool import fill
from upstairs import DETAIL
from humidity import _points
from bristles import getvec,ACTIVE
SS=json.loads((P/'silver.json').read_text())
ROOTS=Path(__file__).resolve().parent/'arbour'/'roots.npz'
ENTRANCE='Close to the temples'
MOUSTACHE='Whiskers • long view'
SKIN='Whiskers • lip follow'
BRUSH='Brush • displacement'
POSITION='Brush • roots'
CONTACT='Brush • bind'
WEIGHT='Brush • weight'
ORIGINAL='Old trim'
def prop(t,name,x,y,ty='FLOAT_VECTOR'):
 n=node(t,'GeometryNodeInputNamedAttribute',x,y,data_type=ty)
 connect(t,n,'Name',name)
 return n.outputs['Attribute']
def read(t,geo,position,idx,x,y):
 a=node(t,'GeometryNodeSampleIndex',x,y,domain='POINT',data_type='FLOAT_VECTOR')
 connect(t,a,'Geometry',geo);connect(t,a,'Value',position);connect(t,a,'Index',idx)
 return a.outputs['Value']
def prep(o,m,idx):
 n,g=start_nodes(MOUSTACHE)
 original=node(n,'GeometryNodeInputPosition',-1407,242).outputs[0]
 w=glide(n,node(n,'ShaderNodeValue',-1154,-584),ACTIVE)
 sel=prop(n,ORIGINAL,-1314,-151,'FLOAT')
 # Keep all earlier and later topology intact. When the closer trim is
 # visible the old form recedes to one point on the host's upper lip.
 slide=read(n,g,original,int(idx),-936,238)
 inverse=calc(n,'SUBTRACT',1.,w,x=-917,y=-269)
 p=vec(n,'SCALE',original,inverse,-563,236);q=vec(n,'SCALE',slide,w,-543,-73)
 pos=vec(n,'ADD',p,q,-260,167)
 attach=node(n,'GeometryNodeSetPosition',27,742)
 connect(n,attach,'Geometry',g);connect(n,attach,'Selection',sel);connect(n,attach,'Position',pos)
 output(n,attach,328,779)
 n.animation_data.action.name=MOUSTACHE
 o.modifiers.new(MOUSTACHE,'NODES').node_group=n
def redraw(o):
 # A shape in bone space, including the corrected shape of each sideburn.
 n,g=start_nodes(ENTRANCE)
 w=glide(n,node(n,'ShaderNodeValue',-1271,28),ACTIVE)
 d=prop(n,BRUSH,-1327,355)
 r=vec(n,'SCALE',d,w,-951,329)
 m=node(n,'GeometryNodeSetPosition',-669,848)
 connect(n,m,'Geometry',g);connect(n,m,'Offset',r)
 output(n,m,-335,884)
 n.animation_data.action.name=ENTRANCE
 i=next(j for j,m in enumerate(o.modifiers) if m.type=='ARMATURE')
 o.modifiers.new(ENTRANCE,'NODES').node_group=n
 o.modifiers.move(len(o.modifiers)-1,i)
def follow(o,body):
 # Read the three vertices of the upper lip triangle to which each hair is
 # attached. A point carried by the head isolates the local skin movement.
 n,g=start_nodes(SKIN)
 n.nodes.active=g.node
 g.node.location.x=-2344
 location=node(n,'GeometryNodeInputPosition',-2020,617).outputs[0]
 source=node(n,'GeometryNodeObjectInfo',-2212,42,transform_space='RELATIVE')
 connect(n,source,'Object',body);connect(n,source,'As Instance',False)
 index=prop(n,CONTACT,-2134,-485)
 w=prop(n,WEIGHT,-2134,-898)
 ref=prop(n,POSITION,-2157,-1604,'FLOAT')
 a=node(n,'ShaderNodeSeparateXYZ',-1765,-476);connect(n,a,'Vector',index)
 b=node(n,'ShaderNodeSeparateXYZ',-1765,-975);connect(n,b,'Vector',w)
 centre=read(n,g,location,ref,-887,-1571)
 actual=None
 for j in range(3):
  sample=read(n,source.outputs['Geometry'],location,a.outputs[j],-1384,532-537*j)
  p=vec(n,'SCALE',sample,b.outputs[j],-1022,445-535*j)
  actual=p if actual is None else vec(n,'ADD',actual,p,-713+204*(j-1),503-341*j)
 weight=glide(n,node(n,'ShaderNodeValue',-334,-1308),ACTIVE)
 d=vec(n,'SCALE',vec(n,'SUBTRACT',actual,centre,-178,-183),weight,82,-75)
 face=node(n,'GeometryNodeSetPosition',381,856)
 connect(n,face,'Geometry',g);connect(n,face,'Selection',ref);connect(n,face,'Offset',d)
 output(n,face,682,908);n.animation_data.action.name=SKIN
 o.modifiers.new(SKIN,'NODES').node_group=n
def apply(sc):
 trim=sc.objects[DETAIL+'142'];face=sc.objects[SS['142']['name']]
 data=dict(np.load(ROOTS))
 assert trim.data.users==1 and face.data.users==1
 assert not trim.data.has_custom_normals
 legacy=np.zeros(len(face.data.vertices),'f');legacy[data['whiskers']]=1.
 fill(face,ORIGINAL,legacy)
 prep(face,legacy,int(data['surface'][0,1]))
 g=data['group'];p=data['anchor'];n=len(trim.data.vertices)
 pos=_points(trim.data)
 assert n==len(data['rest']) and n==4182
 before=getvec(trim.data,'Fitting 142')
 m=trim.data;first=len(m.materials)
 for j,(color,r) in enumerate([('#221615',.429),('#30221e',.524),('#352720',.483),('#47322b',.43),('#665248',.553),('#141014',.497),('#20191a',.482),('#221c1a',.473),('#372d29',.501)]):
  hair=basic('Whiskers • umber %02d'%(j+1),color,r,spec=.28)
  bs=next(v for v in hair.node_tree.nodes if v.type=='BSDF_PRINCIPLED')
  bs.inputs['Sheen Weight'].default_value=.071
  bs.inputs['Sheen Roughness'].default_value=.49
  m.materials.append(hair)
 bm=bmesh.new();bm.from_mesh(m)
 # Every fine hair has a single reference point transformed by the rig
 # and a small closed cross section which tapers towards the end.
 start=np.vstack((p[g],p))
 added=[bm.verts.new(v) for v in start]
 for f,i in zip(data['faces'],data['material']):
  poly=bm.faces.new([added[j] for j in f]);poly.material_index=first+int(i);poly.smooth=True
 bm.to_mesh(m);bm.free();m.update()
 assert np.all(_points(m)[:n]==pos) and np.all(getvec(m,'Fitting 142')[:n]==before)
 assert len(m.vertices)==n+len(start)
 trim.vertex_groups['Head'].add(list(range(n,len(m.vertices))),1.,'REPLACE')
 fill(trim,BRUSH,np.vstack((data['setback'],data['points']-p[g],np.zeros_like(p))))
 def field(v):return np.vstack((np.zeros_like(pos),v[g],np.zeros_like(p)))
 fill(trim,WEIGHT,field(data['weight']))
 fill(trim,CONTACT,field(data['surface']))
 fill(trim,POSITION,np.r_[np.zeros(n),(n+len(g)+g)*data['follow'],np.zeros(len(p))])
 redraw(trim);follow(trim,face)
 trim['Moustache • shafts']=1582
 trim['Combed strands']=len(p)-1582
 trim['Moustache • before']=n
 m.update();trim.update_tag();face.update_tag()
 return len(p),len(m.vertices),len(m.polygons)
def verify(sc):
 o=sc.objects[DETAIL+'142'];body=sc.objects[SS['142']['name']]
 assert o['Moustache • shafts']==1582
 assert len(o.data.vertices)==78954
 assert len(body.data.vertices)==25216
 for ob,k in [(o,ENTRANCE),(o,SKIN),(body,MOUSTACHE)]:
  g=ob.modifiers[k].node_group
  f=g.animation_data.action.fcurves[0]
  assert all(abs(f.evaluate(t))<1.e-7 for t in (1.,847.6,848.1,1151.3,1153.,1440.))
  assert all(abs(f.evaluate(t)-1.)<1.e-7 for t in (873.,946.,983.,1006.,1121.))
 assert any(n.type=='OBJECT_INFO' and n.inputs['Object'].default_value==body for n in o.modifiers[SKIN].node_group.nodes)
 return True
