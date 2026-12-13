"""Redwood darkens and its top coat sharpens where seawater has collected."""
from finishes import *
from surface import prop_time
def weather():
 for m in M.boards:
  t=m.node_tree
  oak=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
  p=node(t,'ShaderNodeNewGeometry',-1948,990).outputs['Position']
  q=vec(t,'SUBTRACT',p,(19.,18.,0.),-1691,1019)
  v=vec(t,'MULTIPLY',q,(1./29,1./64,0),-1491,1007)
  im=tex(t,ART/'deck.png',v,data=True,x=-1287,y=1124)
  im.extension='CLIP'
  split=node(t,'ShaderNodeSeparateXYZ',-967,1043);connect(t,split,0,im)
  wet,pads,age=list(split.outputs)
  tm=node(t,'ShaderNodeValue',-986,1324)
  prop_time(tm.outputs[0],0.,1.)
  since=calc(t,'SUBTRACT',tm,age,x=-698,y=1146)
  a=calc(t,'MULTIPLY_ADD',since,145.,.52,x=-496,y=1340)
  a=calc(t,'MAXIMUM',0.,calc(t,'MINIMUM',1.,a,x=-261,y=1338),x=-62,y=1336)
  value=calc(t,'MULTIPLY_ADD',a,pads,wet,x=134,y=1105)
  moisture=ramp(t,value,[(0.,0.),(.196,.133),(.351,.392),(.518,.896),(.733,.996),(.945,1.)],322,1142)
  src=oak.inputs['Base Color'].links[0].from_socket
  rou=oak.inputs['Roughness'].links[0].from_socket
  tone=rgb(t,'MIX',(1.126,1.161,1.21),(.493,.505,.467),moisture,668,1171)
  shade=rgb(t,'MULTIPLY',src,tone,1,913,612)
  rough=calc(t,'ADD',rou,calc(t,'MULTIPLY_ADD',moisture,-.206,.112,x=711,y=822),x=938,y=363)
  glaze=calc(t,'MULTIPLY_ADD',moisture,.666,.213,x=928,y=1078)
  crough=calc(t,'MULTIPLY_ADD',moisture,-.141,.207,x=946,y=852)
  connect(t,oak,'Base Color',shade);connect(t,oak,'Roughness',rough)
  connect(t,oak,'Coat Weight',glaze);connect(t,oak,'Coat Roughness',crough);connect(t,oak,'Coat IOR',1.397)
  oak.location=(1205,525)
  next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').location=(1599,520)
