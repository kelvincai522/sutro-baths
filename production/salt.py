"""Small signs of salt, water and age at scale. All lengths in metres."""
from finishes import *
def surface(m):
 t=m.node_tree
 p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
 old=p.inputs['Base Color']
 if old.links:old=old.links[0].from_socket
 else:old=tuple(old.default_value)
 return t,p,old
def linked(p,key):
 r=p.inputs[key]
 return r.links[0].from_socket if r.links else r.default_value
def weatherline(m):
 t,b,old=surface(m)
 pos=node(t,'ShaderNodeNewGeometry',-2058,1213).outputs['Position']
 xyz=node(t,'ShaderNodeSeparateXYZ',-1718,1769);connect(t,xyz,0,pos)
 rain=noise(t,vec(t,'MULTIPLY',pos,(1.,1.,.186),-1772,1201),14.12,4,.738,-1528,1244)
 chips=noise(t,pos,51.42,4,.658,-1469,822)
 line=calc(t,'MULTIPLY_ADD',chips,.112,xyz.outputs[2],x=-1203,y=1857)
 line=calc(t,'MULTIPLY_ADD',rain,-.332,line,x=-963,y=1681)
 field=calc(t,'MULTIPLY_ADD',line,1.951,.319,x=-677,y=1581)
 wet=ramp(t,field,[(0,(.413,.513,.532)),(.159,(.486,.566,.599)),(.24,(.666,.682,.675)),(.278,(.94,.941,.922)),(.304,(1.129,1.171,1.094)),(.319,(.772,.794,.683)),(.397,(.845,.862,.795)),(.712,1)],-434,1624)
 damp=ramp(t,field,[(0,1.),(.331,.664),(.453,.311),(.742,0)],-417,1203)
 adjusted=rgb(t,'MULTIPLY',old,wet,1,274,1257)
 rough=calc(t,'MULTIPLY_ADD',damp,-.263,linked(b,'Roughness'),x=298,y=899)
 coat=calc(t,'MULTIPLY',damp,.187,x=502,y=757)
 connect(t,b,'Base Color',adjusted);connect(t,b,'Roughness',rough);connect(t,b,'Coat Weight',coat);connect(t,b,'Coat IOR',1.364)
 b.location=(783,567)
 next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').location=(1210,625)
def patina(m,ferrous=True,strength=1):
 t,b,old=surface(m)
 pos=node(t,'ShaderNodeNewGeometry',-1750,1779).outputs['Position']
 drip=noise(t,vec(t,'MULTIPLY',pos,(1.38,1.38,.116),-1472,1622),8.481,4.368,.748,-1273,1559)
 chip=noise(t,pos,68.4,3.248,.671,-1214,1051)
 pock=calc(t,'MULTIPLY_ADD',drip,1.373,chip,x=-802,y=1517)
 grain=calc(t,'MULTIPLY',pock,.421,x=-543,y=1359)
 wear=ramp(t,grain,[(.42,0),(.576,.033*strength),(.635,.104*strength),(.673,.64*strength),(.71,.88*strength)],-319,1255)
 closed=(.106,.034,.014) if ferrous else (.094,.068,.042)
 color=rgb(t,'MIX',old,closed,wear,276,824)
 rough=calc(t,'MULTIPLY_ADD',wear,.306,linked(b,'Roughness'),x=356,y=579)
 connect(t,b,'Base Color',color);connect(t,b,'Roughness',rough)
 b.location=(794,599)
 next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').location=(1229,511)
def globes():
 m,t=mat('06 · Opaline glass • prismatic ribs','#fff1cf')
 p=node(t,'ShaderNodeNewGeometry',-1555,294).outputs['Position']
 sep=node(t,'ShaderNodeSeparateXYZ',-1300,340);connect(t,sep,0,p)
 r=calc(t,'MULTIPLY',sep.outputs['Z'],372.9,x=-1079,y=512)
 g=calc(t,'SINE',r,x=-843,y=548)
 freckles=noise(t,p,122.3,2.1,.54,-1154,-35)
 variation=calc(t,'MULTIPLY_ADD',freckles,.113,1.009,x=-784,y=60)
 ripple=calc(t,'MULTIPLY_ADD',g,.042,variation,x=-546,y=179)
 fr=node(t,'ShaderNodeFresnel',-817,815)
 fr.inputs['IOR'].default_value=1.51
 shade=ramp(t,fr,[(0.,(.998,.721,.393)),(.149,(.927,.651,.32)),(.486,(.591,.372,.184)),(1.,(.225,.141,.076))],-518,708)
 a=rgb(t,'MULTIPLY',shade,ripple,1,-196,629)
 s=bsdf(t,(.721,.642,.473),.357,.118,emit=a,power=3.516,spec=.434,coat=.072)
 finish(t,s)
 m.cycles.emission_sampling='NONE';M.light=m
def fronds():
 for m in M.leaves:
  t,b,old=surface(m)
  p=node(t,'ShaderNodeTexCoord',-1582,329).outputs['Object']
  pigment=noise(t,p,15.63,3.68,.67,-1275,858)
  age=noise(t,p,1.584,2.6,.65,-1088,220)
  rem=ramp(t,pigment,[(.0,(.32,.43,.42)),(.37,(.84,.892,.781)),(.684,(1.263,1.295,1.166)),(1,(1.662,1.47,1.297))],-948,893)
  n=rgb(t,'MULTIPLY',old,rem,.934,-580,836)
  warm=ramp(t,age,[(0,(1.318,.631,.42)),(.27,(1.171,1.084,.721)),(.67,(.69,.896,.834)),(.931,(.494,.717,.534))],-710,322)
  color=rgb(t,'MULTIPLY',n,warm,.844,-288,672)
  connect(t,b,'Base Color',color)
  relief=bump(t,pigment,.00336,.312,-208,-69)
  connect(t,b,'Normal',relief)
  a=next(n for n in t.nodes if n.type=='BSDF_TRANSLUCENT')
  connect(t,a,'Color',rgb(t,'MULTIPLY',color,1.827,1,-62,-413))
  b.inputs['Roughness'].default_value=.497
def detail():
 for m in M.plinth,M.plaster:weatherline(m)
 for m,f,a in [(M.iron,True,.691),(M.edge,True,.49),(M.roof,True,.537),(M.pale,False,.624),(M.trim,False,.457),(M.paint,False,.368),(M.bottle,False,.628),(M.door,False,.445),(M.sash,False,.343),(M.pane,False,.536),(M.picket,False,.436)]:
  patina(m,f,a)
 fronds()
 globes()
