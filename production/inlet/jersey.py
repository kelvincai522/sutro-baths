"""Wet wool. Local detail over larger moving folds at the beginning of the shot."""
import json
from inlet import palette
from pummel import weave
from collections import Counter
TIMING=[(1,2.31),(54,1.996),(121,2.33),(182,2.72),(231.,17.4),(1441.,17.4)]
def people():
 book=dict(palette.company())
 book.update({q['seed']:q for q in json.load(open(palette.BASE/'geometry/perf/sun.json'))['people']})
 return {k:book[k]['name'] for k in palette.CLEAR}
from damask import (company,ROOT,np,TAG,fill,texture,node,axes,weight,current,connect,rgb,bump,calc)
def panels(sc,k,keys):
 # Assign geometry and color only to the selected upper body. The cast members still share their base meshes.
 desc=company()[k]
 o=sc.objects[desc['name']]
 with np.load(ROOT/'geometry'/'people'/(desc['key']+'.npz')) as q:
  delta,pigment=texture(q,desc['key'],k)
  slots=list(q['materials'])
 assert len(o.data.vertices)==len(delta)
 tag=TAG+' '+str(k)
 if o.data.users>1:o.data=o.data.copy()
 fill(o,tag,pigment)

 for name in ('cloth','logo'):
  if name not in slots:continue
  pivot=o.material_slots[slots.index(name)]
  mat=pivot.material
  if pivot.link=='DATA':pivot.link='OBJECT';pivot.material=mat
  if mat.users>1:mat=mat.copy();mat.name='Wet jersey • '+str(k)+' '+name;pivot.material=mat
  t=mat.node_tree
  if t.animation_data and t.animation_data.action and t.animation_data.action.users>1:t.animation_data.action=t.animation_data.action.copy()
  mx=max(q.location.x for q in t.nodes)+408.
  attr=node(t,'ShaderNodeAttribute',mx-1041,-1933,attribute_name=tag)
  damp,depth,margin=axes(t,attr.outputs['Vector'],mx-821,-1867)
  w=weight(t,keys,mx-802,-2211)
  for j,b in enumerate(q for q in list(t.nodes) if q.type=='BSDF_PRINCIPLED'):
   y=370-1742*j
   base=current(b.inputs['Base Color'])
   connect(t,b,'Base Color',rgb(t,'MULTIPLY',base,damp,w,mx+36,y-112))
   sock=b.inputs['Normal']
   micro=bump(t,depth,.0174,calc(t,'MULTIPLY',w,.89,x=mx-241,y=y-411),mx+39,y-354,current(sock) if sock.links else None)
   connect(t,b,'Normal',micro);b.location.x=mx+399
  for q in t.nodes:
   if q.type=='OUTPUT_MATERIAL':q.location.x=mx+1289
   if q.type=='MIX_SHADER':q.location.x=mx+991
 return k
def apply(sc):
 for k in (441,442):panels(sc,k,[(1.,.729),(104.,.81),(201.,.729),(231.,0.),(1441.,0.)])
 tally=palette.apply(sc)
 for k,n in people().items():
  o=sc.objects[n]
  for sl in o.material_slots:
   m=sl.material
   if not m or not m.use_nodes or 'jersey' not in m.name:continue
   a=m.node_tree.animation_data
   if a and a.action and a.action.users>1:a.action=a.action.copy()
  count=weave.sew(o,TIMING)
  tally[k].append(count)
 for k in (441,442):
  assert tally[k][3]>0,(k,tally[k])
 return dict(Counter(tuple(n) for n in tally.values()))
def verify(sc):
 n=0
 for k,name in people().items():
  o=sc.objects[name]
  assert any(m.type=='NODES' and m.node_group and m.node_group.name==palette.dye.SUPPORT for m in o.modifiers)
  for sl in o.material_slots:
   m=sl.material
   if not m or not m.use_nodes:continue
   for b in m.node_tree.nodes:
    if b.type!='BUMP' or b.label!=weave.MARK:continue
    path=b.inputs['Distance'].path_from_id('default_value')
    c=m.node_tree.animation_data.action.fcurves.find(path)
    assert c and abs(c.evaluate(1.)-.00231)<.000001 and abs(c.evaluate(232.)-.0174)<.000001
    n+=1
 assert n>=2
 return n
