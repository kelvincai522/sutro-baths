"""Fine strands wound over the chignons and pinned above the ear."""
import bpy,bmesh,numpy as np
from pathlib import Path
from finishes import node,connect,calc,vec,basic
from fibreline import prop,read
from bristles import ACTIVE,getvec
from humidity import _points
from splash import start_nodes,output
from wetwool import fill
from upstairs import DETAIL
from reply import glide
P=Path(__file__).resolve().parent/'arbour'
PEOPLE=(137,138,141)
TITLE='A curl above the ear'
SKETCH='Hair • placement'
SOURCE='Hair • trace'
INDEX='Hair • pin'
def shaders():
 lights=[('#151116',.484),('#24191a',.445),('#2d211e',.478),('#35221c',.497),('#443028',.467),('#604237',.434)]
 darks=[('#080911',.461),('#110f14',.529),('#131219',.492),('#1d191e',.466),('#2a2021',.499),('#342728',.438)]
 result=[]
 for i,(color,r) in enumerate(lights+darks):
  m=basic('Chignon • softly combed %02d'%(i+1),color,r,spec=.237)
  b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  b.inputs['Sheen Weight'].default_value=.071
  b.inputs['Sheen Roughness'].default_value=.561
  result.append(m)
 return result
def group():
 n,g=start_nodes(TITLE)
 g.node.location.x=-2124
 idx=prop(n,INDEX,-2144,-587,'FLOAT')
 trace=prop(n,SOURCE,-1672,-416)
 pos=node(n,'GeometryNodeInputPosition',-2137,-303)
 sample=read(n,g,pos.outputs[0],idx,-1832,-76)
 moving=vec(n,'SUBTRACT',sample,trace,-1456,-119)
 delta=vec(n,'SCALE',moving,calc(n,'GREATER_THAN',idx,0.,x=-1478,y=-661),-1194,-374)
 shape=prop(n,SKETCH,-1283,231)
 total=vec(n,'ADD',shape,delta,-913,161)
 amp=glide(n,node(n,'ShaderNodeValue',-929,-326),ACTIVE)
 off=vec(n,'SCALE',total,amp,-655,125)
 pose=node(n,'GeometryNodeSetPosition',-401,704)
 connect(n,pose,'Geometry',g);connect(n,pose,'Offset',off)
 output(n,pose,-118,747)
 n.animation_data.action.name=TITLE
 return n
def install(ob,k,gn,mats):
 a=dict(np.load(P/('bundle'+str(k)+'.npz')))
 me=ob.data
 assert me.users==1 and not me.has_custom_normals
 old=_points(me)
 m=len(old)
 assert len(a['shift'])==m
 assert 0<min(a['ref'])<max(a['ref'])<m
 first=len(me.materials);fitting='Fitting '+str(k);val=getvec(me,fitting)
 offset=6 if k==138 else 0
 for j in range(6):me.materials.append(mats[offset+j])
 bm=bmesh.new();bm.from_mesh(me)
 new=[bm.verts.new(v) for v in a['base']]
 for f,idx in zip(a['faces'],a['slots']):
  x=bm.faces.new([new[j] for j in f]);x.smooth=True;x.material_index=first+int(idx)
 bm.to_mesh(me);bm.free();me.update()
 assert np.array_equal(_points(me)[:m],old) and np.array_equal(getvec(me,fitting)[:m],val)
 ob.vertex_groups['Head'].add(list(range(m,len(me.vertices))),1.,'REPLACE')
 fill(ob,SKETCH,np.vstack((a['shift'],a['open'])))
 fill(ob,INDEX,np.r_[np.zeros(m),a['ref']])
 fill(ob,SOURCE,np.vstack((old,a['source'])))
 idx=next(j for j,v in enumerate(ob.modifiers) if v.type=='ARMATURE')
 ob.modifiers.new(TITLE,'NODES').node_group=gn
 ob.modifiers.move(len(ob.modifiers)-1,idx)
 ob['Chignon • strands']=int(a['count'])
 me.update();ob.update_tag()
 return m,len(me.vertices),len(me.polygons)
def apply(sc):
 mats=shaders()
 n=group()
 return {k:install(sc.objects[DETAIL+str(k)],k,n,mats) for k in PEOPLE}
def verify(sc):
 for k,count,size in zip(PEOPLE,[2059,2059,1751],[150356,154748,124432]):
  o=sc.objects[DETAIL+str(k)]
  assert o['Chignon • strands']==count and len(o.data.vertices)==size
  g=o.modifiers[TITLE].node_group
  c=g.animation_data.action.fcurves[0]
  assert c.evaluate(1.)==c.evaluate(848.21)==c.evaluate(1151.)==c.evaluate(1440.)==0.
  assert c.evaluate(942.)==c.evaluate(989.)==1.
 return True
