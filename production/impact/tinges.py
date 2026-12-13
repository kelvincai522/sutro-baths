"""Follow the local tension in the diver's suit and on the waiting deck."""
import bpy,numpy as np
import dilation as dye
import onlookers
ACTIVE=[54,247,445,540,541,542,543,544]
FACES='The first board • tension in wet skin'
KNIT='The first board • tension in wool'
SUPPORT='At the board • local surface stretch'
COLOURS={54:(1.035,.958,.922),247:(.991,.953,.936),445:(.924,.943,.913),540:(.883,.845,.811),541:(1.,.923,.912),542:(.938,.907,.886),543:(.862,.829,.805),544:(1.,.96,.93)}
def find(sc,k):
 return sc.objects['Spring dive'] if k==54 else onlookers.actor(sc,k)
def validate(sc):
 for k in ACTIVE:
  body=find(sc,k)
  assert dye.REST in body.data.attributes and SUPPORT in body.modifiers
  assert body.modifiers[SUPPORT].node_group==bpy.data.node_groups[dye.SUPPORT]
 for label in (FACES,KNIT):
  tree=bpy.data.node_groups[label]
  assert all(ln.is_valid for ln in tree.links)
  fc=tree.animation_data.action.fcurves[0]
  assert max(abs(fc.evaluate(i)) for i in (0.,387.,389.,389.632,504.,506.,645.,1440.))<.0001
  assert fc.evaluate(416.)>.86 and fc.evaluate(442.)>.9 and fc.evaluate(462.)>.64
 return len(ACTIVE)
def apply(sc):
 assert FACES not in bpy.data.node_groups
 old=dye.PRESENT
 try:
  dye.PRESENT=[(1.,0.),(390.,0.),(409.,.927),(430.,1.),(443.,.953),(457.,.758),(475.,.693),(499.,0.),(1441.,0.)]
  skin=dye.transfer();skin.name=FACES
  cloth=dye.transfer(True);cloth.name=KNIT
 finally:dye.PRESENT=old
 grp=bpy.data.node_groups[dye.SUPPORT]
 tally={}
 for k in ACTIVE:
  o=find(sc,k)
  assert not o.modifiers.get(SUPPORT)
  dye.rest(o.data)
  mod=o.modifiers.new(SUPPORT,'NODES');mod.node_group=grp
  tally[k]=(dye.getmat(o,k,'skin',skin),dye.getmat(o,k,'cloth',cloth))
  for m in o.material_slots:
   if not m.material or not m.material.use_nodes:continue
   for nd in m.material.node_tree.nodes:
    if nd.type=='GROUP' and nd.node_tree==skin:
     nd.inputs['Tint'].default_value=(*COLOURS[k],1.)
    if nd.type=='GROUP' and nd.node_tree==cloth and k==54:
     nd.inputs['Tint'].default_value=(1.077,1.038,1.043,1.)
  o['Fabric and skin']='The radius and shade of the highlight respond to the change in surface area at each point on the mesh.'
 validate(sc)
 return tally
