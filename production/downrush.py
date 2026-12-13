"""The slide seats the riders into folds at their waists. Account for
hand pressure and the release of the held breath during their descent."""
from castdetails import ROLES
import bpy,numpy as np
import salon,hero,onlookers,damask,fitted
from islanders import arc,ease
from onlookers import actor,company
from pathlib import Path
MODEL=Path(__file__).resolve().parent/'geometry'/'people'
RIDES={79:('Toboggan',640,676,723,761),83:('Warm plunge',932,1043,1134,1196),449:('West',1169,1248,1332,1397)}
WATCH=(556,557,558,559,560,579,580,581,582,583,584)
def identification():
 for k in (79,83):
  name,key=ROLES[RIDES[k][0]][:2]
  company()[k]=dict(name=name,key=key,seed=k)
def reaction(o,k,a,b,c,d):
 # The first portrait pass used each actor's original expression.
 # Recompute mouth, pursing, cheek and eyelid curves against the final rig.
 # Retain the identity scale outside the span of the new gesture.
 name='Portrait modeling • '+str(k)
 g=bpy.data.node_groups[name]
 fr,w=salon.values(o.parent,k,(int(a),int(b),int(d)+36))
 channels={n.label:n.outputs[0].path_from_id('default_value') for n in g.nodes if n.type=='VALUE'}
 for j,label in enumerate(('Person','Diction','Eyelids','Lip round')):
  path=channels[label]
  fc=next(q for q in g.animation_data.action.fcurves if q.data_path==path)
  pts=[(p.co.x,p.co.y) for p in fc.keyframe_points if p.co.x<a or p.co.x>d]
  for f,v in zip(fr,w[:,j]):
   if f<a or f>d:continue
   old=fc.evaluate(float(f))
   # Match the original expression at the end of a gesture.
   weight=ease(f,a,a+8)*ease(f,d,c)
   pts.append((f,old*(1-weight)+weight*v))
  fitted.edit(fc,pts,'LINEAR')
def arrive(o,k):
 # Let the spectators' details be visible before they start turning to the
 # slide. Their later poses and actions, from 768 onward, remain unchanged.
 n=0
 for m in o.material_slots:
  mat=m.material
  if mat is None or mat.users!=1 or not mat.use_nodes:continue
  t=mat.node_tree
  if not t.animation_data or not t.animation_data.action:continue
  for fc in t.animation_data.action.fcurves:
   pt=fc.keyframe_points
   if len(pt)!=4:continue
   f1,f2=pt[1].co.x,pt[2].co.x
   if not (720<=f1<755 and 753<=f2<773):continue
   if not (pt[1].co.y==0. and pt[2].co.y==1.):continue
   fitted.edit(fc,[(1.,0.),(640.,0.),(679.,1.),(1440.,1.)]);n+=1
 g=bpy.data.node_groups.get('Jersey • gathering '+str(k))
 if g:
  fc=g.animation_data.action.fcurves[0]
  fitted.edit(fc,[(1.,0.),(640.,0.),(679.,1.),(1441.,1.)]);n+=1
 if 'Portrait modeling • '+str(k) in bpy.data.node_groups:
  reaction(o,k,640,677,765,781)
 return n
def rider(sc,k):
 role,a,b,c,d=RIDES[k]
 o=actor(sc,k)
 key=company()[k]['key']
 with np.load(MODEL/(key+'.npz')) as q:slots=list(q['materials'])
 # The forward view of the cold plunge has a separate head of hair and
 # animated beads of water, all sharing one facial deformation.
 if k==79:
  assert 'Portrait modeling • 79' not in bpy.data.node_groups
  rim=sc.objects[role+' • hair and beads']
  fr,w=salon.values(o.parent,k,(a,b,789))
  w*=salon.ease((785.-fr)/24.)[:,None]
  salon.bind(k,o,rim,fr,w)
  hero.bypass(o,k,slots,(a,b,d,785))
 else:
  reaction(o,k,b-10,b,c+2,min(c+19,d))
 scale={79:.892,83:.837,449:.927}[k]
 turns={79:[(684,.844),(694,.609),(705,1.),(710,.813),(718,.502),(723,.72),(732,.32)],
        83:[(1064,.684),(1091,.904),(1108,.537),(1116,.871),(1125,.5),(1131,.79),(1144,.261)],
        449:[(1261,.663),(1288,.914),(1301,.498),(1309,.755),(1322,.54),(1330,.83),(1339,.387)]}
 keys=[(1.,0.),(a,0.),(b,.79),*turns[k],(d,.31),(d+11,0.),(1440.,0.)]
 damask.tailor(sc,k,keys,scale)
 tint={79:(.879,.846,.828),83:(.939,.935,.871),449:(.943,.891,.857)}[k]
 onlookers.skin(o,k,(a,b),tint,.981)
 # Skin shading follows through the remaining part of the exit.
 return k
def apply(sc):
 identification()
 riders=[rider(sc,k) for k in RIDES]
 changed={k:arrive(actor(sc,k),k) for k in WATCH}
 print('Early details',changed,flush=True)
 sc.frame_set(1);bpy.context.view_layer.update()
 return riders
