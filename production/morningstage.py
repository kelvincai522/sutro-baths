"""Arrange the first half of the film to match the return journey."""
import bpy,numpy as np,json
from pathlib import Path
from fitted import curve,edit
import fitted,sunpeople,damask,unfurl,humidity,sills,onlookers,windline
from tideworks import switch
from castdetails import ROLES
from reactionpass import arc,pulse,xq,yq,zq
def lead(c,a=437.,b=484.,yes=1.,off=0.,step=False):
 marks=[tuple(q.co) for q in c.keyframe_points if q.co.x>b]
 edit(c,[(1.,yes),(a,yes),(b,off),*marks],'CONSTANT' if step else 'BEZIER')
 return c
def north(sc):
 # Early sun and close pass use the same texture and hardware. Change while underwater.
 p=bpy.data.materials['03 · Sage wall boards'].node_tree
 def gain(t,label):
  n=next(q for q in t.nodes if q.type=='VALUE' and q.label==label)
  return curve(t,n.outputs[0].path_from_id('default_value'))
 lead(gain(p,'Pine boards'))
 for m in sorted(sills.selected):lead(gain(bpy.data.materials[m].node_tree,'Worn shellac'))
 for name in sills.GALLERY[:2]:
  o=sc.objects[name]
  for c in o.animation_data.action.fcurves:
   if c.data_path.startswith('modifiers[') and ('Rounded by hand' in c.data_path or 'Stock' in c.data_path):lead(c,449.,450.,step=True)
 booth=sc.objects[sills.booth]
 for c in booth.animation_data.action.fcurves:
  if c.data_path in ('hide_render','hide_viewport'):lead(c,449.,450.,0.,1.,True)
 for ob in sc.objects:
  if ob.type!='MESH' or not ob.data.shape_keys:continue
  ks=ob.data.shape_keys
  for n in [humidity.CLOTH,humidity.LEAF]:
   if n in ks.key_blocks:
    lead(curve(ks,ks.key_blocks[n].path_from_id('value')))
 lead(curve(bpy.data.node_groups[humidity.FADE],'default_value'))
 unfurl.early(sc)
 return booth.name
def swan(k,p):
 f=p.frame
 if k==54:
  a=arc(f,399.,402.4,406.3,412.5)
  b=arc(f,401.,408.,412.6,416.4)
  p.add('Hand.R',zq(-3.64*b) @ yq(7.74*a))
  p.add('Hand.L',zq(4.75*a-3.*b) @ xq(3.73*a+3.2*b))
  p.add('Foot.L',yq(3.57*a) @ xq(5.73*b))
  p.add('Foot.R',yq(-1.77*b) @ xq(3.4*b))
def extra(sc):
 # Pose a small relaxation of the fingertips after takeoff.
 o=sc.objects[ROLES['Approach'][0]];r=o.parent
 from reactionpass import Actor
 p=Actor(r);p.perform(54,(395,419),swan)
 p.action.update_tag();r.update_tag()
 onlookers.company().update(sunpeople.roster)
 for k in list(range(479,490))+[496,497,506,507,508,511]+list(range(514,520))+list(range(529,552))+[225,241,242,246,250,252,443,445]:
  o=onlookers.actor(sc,k)
  label='Jersey • gathering '+str(k)
  end=274. if k<511 and k>460 else 389. if k<529 and k>460 else 534. if k<540 and k>460 else 655.
  marks=[(1.,1.),(end-47.,1.),(end,0.),(1441.,0.)]
  if label in bpy.data.node_groups:
   lead(curve(bpy.data.node_groups[label],'default_value'),end-47.,end)
   for slot in o.material_slots:
    t=slot.material.node_tree
    if not t:continue
    for n in t.nodes:
     if n.type=='VALUE' and n.label=='Light over creased wool':
      c=curve(t,n.outputs[0].path_from_id('default_value'))
      lead(c,end-47.,end)
  else:
   damask.tailor(sc,k,marks,.783 if k in [443,225,241,242,246,250,252,445] else 1.)
 # The diving costume has the same knit. Its wearer has a separate high-detail object on the approach.
 onlookers.company()[54]=dict(key=ROLES['Approach'][1],name=ROLES['Approach'][0])
 damask.tailor(sc,54,[(1.,1.),(449.,1.),(503.,0.),(1440.,0.)],.731)
 return len([g for g in bpy.data.node_groups if g.name.startswith('Jersey • gathering ')])
def apply(sc):
 import islanders,hero,flyoff,spindrift,soundings,entry443b,trail
 assert windline.apply(sc)==8
 print('Handrail and joinery',north(sc),flush=True)
 print('Spray',spindrift.apply(sc),flush=True)
 assert len(islanders.apply(sc))==71
 assert hero.apply(sc)==[242,54]
 assert fitted.apply(sc,False)==(40,43)
 print('Jerseys',extra(sc),flush=True)
 flyoff.apply(sc,54)
 print('Drop from the rings',soundings.apply(sc),flush=True)
 print(entry443b.apply(sc),flush=True)
 print(trail.apply(sc,beads=True),flush=True)
 sc.frame_set(1);bpy.context.view_layer.update()
 print('Ready',len(sc.objects),len(bpy.data.objects),len(bpy.data.actions),flush=True)
