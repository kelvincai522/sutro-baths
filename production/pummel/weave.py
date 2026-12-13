"""An embossed stitch on top of the resolved folds. Preserve the tint and the motion."""
MARK='Rib relief in millimetres'
def sew(o,timing):
 out=[]
 for slot in o.material_slots:
  mat=slot.material
  if not mat or not mat.use_nodes:continue
  tree=mat.node_tree
  if not any(nd.type=='VALUE' and nd.label=='Light over creased wool' for nd in tree.nodes):continue
  for nd in tree.nodes:
   if nd.type!='BUMP':continue
   d=nd.inputs['Distance']
   if d.links or abs(d.default_value-.0174)>1.e-6:continue
   assert mat.users==1 and slot.link=='OBJECT',(mat.name,mat.users)
   path=d.path_from_id('default_value')
   assert not tree.animation_data.action.fcurves.find(path)
   nd.label=MARK
   for f,h in timing:
    d.default_value=.001*h
    d.keyframe_insert(data_path='default_value',frame=f,group=MARK)
   fc=tree.animation_data.action.fcurves.find(path)
   for k in fc.keyframe_points:k.interpolation='LINEAR'
   fc.update()
   out.append(nd.name)
 return len(out)
def apply(sc):
 import onlookers
 from pummel import light
 from impact import tinges
 xs={}
 for k in sorted(set(tinges.ACTIVE+light.RINGS)):
  o=tinges.find(sc,k)
  timing=[(1,17.4)]
  if k in tinges.ACTIVE:timing.extend([(390,17.4),(410,2.65),(472,2.65),(504,17.4)])
  if k in light.RINGS:timing.extend([(517,17.4),(546,1.75),(620,1.75),(651,17.4)])
  timing.append((1441,17.4))
  xs[k]=sew(o,timing)
 for k in (445,549,443):assert xs[k]>0,(k,xs)
 return xs
