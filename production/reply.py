"""Lip coarticulation, cheeks, eyebrows, changes in skin tone and the few
frames between the lifted hand and the return to the clock railing."""
from finishes import *
from wetwool import fill
from splash import start_nodes,output
from vocalis import P,MODELS,control,selection
from handles import morph
import json
def glide(tree,n,curve):
 feed=n.outputs[0]
 for f,v in [(1,0.),*curve,(1440,0.)]:
  feed.default_value=v
  feed.keyframe_insert('default_value',frame=float(f),group='During the exchange')
 c=tree.animation_data.action.fcurves.find(feed.path_from_id('default_value'))
 for pt in c.keyframe_points:
  pt.interpolation='BEZIER'
  pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
 c.update()
 return feed
def portrait(k,face,trim,slots):
 name='Face • conversation '+str(k)
 key=str(k)
 g,inp=start_nodes(name)
 movement=None
 names=['closure','projection','stretch','cheeks','brow']
 titles=['Lips together','Round the vowel','Pull corners','Cheek and lid','Raise brow']
 curves=control(k)
 read=np.load(P/('reply%d.npz'%k))
 for i,label in enumerate(names):
  tag='Clock • '+label
  for code,o in [('b',face),('a',trim)]:fill(o,tag,read[code+label])
  y=377-501*i
  v=node(g,'GeometryNodeInputNamedAttribute',-1434,y,data_type='FLOAT_VECTOR');connect(g,v,'Name',tag)
  w=node(g,'ShaderNodeValue',-1434,y-263);w.label=titles[i]
  d=vec(g,'SCALE',v,glide(g,w,curves[i]),-1168,y)
  movement=d if i==0 else vec(g,'ADD',movement,d,-932+230*(i-1),468-273*i)
 p=node(g,'GeometryNodeSetPosition',57,758)
 connect(g,p,0,inp);connect(g,p,'Offset',movement);output(g,p,319,812)
 g.animation_data.action.name='Conversation under the clock • '+key
 for o in [face,trim]:
  mod=o.modifiers.new('Conversation','NODES');mod.node_group=g
  o.modifiers.move(len(o.modifiers)-1,0)
 # A small modification to the reflectance in the nasolabial folds, lips
 # and underside of the eyes. Keep daylight in the eyes and glasses.
 for tag in ['tint','contrast']:fill(face,'Skin • '+tag,read['b'+tag])
 mat=face.material_slots[slots.index('skin')].material
 assert mat.users==1,(mat.name,mat.users)
 t=mat.node_tree
 mask=glide(t,node(t,'ShaderNodeValue',-1395,-4371),[(865,0.),(891,.919),(988,.919),(1034,0.)])
 response=glide(t,node(t,'ShaderNodeValue',-1395,-4691),[(f+.57,v) for f,v in curves[3]])
 a=node(t,'ShaderNodeAttribute',-1378,-3511,attribute_name='Skin • tint').outputs['Vector']
 b=node(t,'ShaderNodeAttribute',-1378,-3953,attribute_name='Skin • contrast').outputs['Vector']
 color=rgb(t,'MULTIPLY',a,b,response,-1005,-3693)
 for i,bs in enumerate([n for n in t.nodes if n.type=='BSDF_PRINCIPLED']):
  x,y=bs.location
  for n in t.nodes:
   if n.location.x>=x and n.type in ('OUTPUT_MATERIAL','BSDF_PRINCIPLED','MIX_SHADER'):n.location.x+=341
  base=bs.inputs['Base Color'].links[0].from_socket
  shade=rgb(t,'MULTIPLY',base,color,mask,x+25,y+33)
  connect(t,bs,'Base Color',shade)
  if bs.inputs['Emission Color'].links:
   old=bs.inputs['Emission Color'].links[0].from_socket
   connect(t,bs,'Emission Color',rgb(t,'MULTIPLY',old,color,mask,x+55,y-271))
 return name
def apply(sc):
 info=json.loads((P/'silver.json').read_text())
 labels=[]
 for k in selection:
  rec=info[str(k)]
  o=sc.objects[rec['name']]
  slots=list(np.load(MODELS/(rec['key']+'.npz'))['materials'])
  trim=sc.objects['North gallery • dress details '+str(k)]
  labels.append(portrait(k,o,trim,slots))
  if k==136:
   a=np.load(P/'hand136.npz')
   moments=[
    ('fold',[(911,0.),(915,.39),(919,.64),(924,.16),(927,0.),(931,.13),(934,.67),(937,.46),(941,.0),(947,.41),(951,.58),(955,0.)]),
    ('unroll',[(923,0.),(926,.52),(928,.33),(931,0.),(937,0.),(940,.32),(945,0.)]),
    ('oppose',[(914,0.),(919,.82),(924,.73),(929,.19),(933,.27),(937,.55),(942,.29),(949,.71),(955,0.)])]
   for tag,keys in moments:
    g=morph(o,a[tag],'Right hand • '+tag,'Palm • '+tag,[(1,0.),*keys,(1440.,0.)])
    assert len(g.animation_data.action.fcurves)==1
    c=g.animation_data.action.fcurves[0]
    assert c.evaluate(909)==0. and c.evaluate(956)==0.
   o['Gesture']='After the heel of the hand lifts from the mahogany, the thumb and small finger turn inward. Fingers straighten on the beat of speech, and find their old position for the return.'
 sc.frame_set(1);bpy.context.view_layer.update()
 return labels
