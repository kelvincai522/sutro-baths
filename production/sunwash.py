"""Tint is independent of perspiration. Break up a single plastic-looking highlight into small patches."""
from finishes import *
from salt import linked
def portrait(t,b,old,exposed):
 for n in t.nodes:
  if n.type in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL') or n.type=='GROUP' and n.node_tree.name.startswith('Sea light'):n.location.x+=811
 attr=node(t,'ShaderNodeAttribute',-1253,-1438,attribute_name='Gloss mask')
 parts=node(t,'ShaderNodeSeparateXYZ',-933,-1438)
 connect(t,parts,0,attr.outputs['Vector'])
 wet,beard,flush=parts.outputs
 uv=node(t,'ShaderNodeTexCoord',-2073,-2042).outputs['Generated']
 p=vec(t,'MULTIPLY',uv,(1.11,.409,1.783),-1745,-2042)
 scuff=noise(t,p,29.218,2.61,.632,-1462,-1937)
 dot=noise(t,p,427.391,2.14,.526,-1458,-2454)
 contact=calc(t,'MULTIPLY_ADD',wet,.794,scuff,x=-685,y=-1672)
 gloss=ramp(t,contact,[(.499,.035),(.711,.083),(.823,.157),(.902,.596),(1.,1.)],-469,-1708,'EASE')
 breakup=calc(t,'MULTIPLY_ADD',gloss,.611,.103 if exposed else .569,x=-64,y=-1659)
 glint=calc(t,'MULTIPLY',linked(b,'Coat Weight'),breakup,x=329,y=-1548)
 connect(t,b,'Coat Weight',glint)
 coat=calc(t,'MULTIPLY_ADD',gloss,-.099,.243 if exposed else .186,x=124,y=-1782)
 connect(t,b,'Coat Roughness',coat)
 h=calc(t,'MULTIPLY_ADD',gloss,-.103,.093 if exposed else .033,x=529,y=-1498)
 connect(t,b,'Roughness',calc(t,'ADD',h,linked(b,'Roughness'),x=828,y=-644))
 connect(t,b,'Specular IOR Level',.311 if exposed else .355)
 # Small veins and follicles have little effect on distance shots.
 stubble=calc(t,'MULTIPLY',beard,.469,x=-357,y=-1424)
 sky=ramp(t,dot,[(.101,(.188,.114,.15)),(.417,(.359,.291,.291)),(.521,(.885,.868,.899)),(.652,(1.145,1.21,1.16))],-655,-2237)
 col=rgb(t,'MULTIPLY',old,sky,stubble,1034,852)
 tight=calc(t,'MULTIPLY_ADD',beard,.214,.04,x=501,y=-1852)
 root=bump(t,dot,.00053,tight,1095,-1478,linked(b,'Normal'))
 connect(t,b,'Normal',root)
 connect(t,b,'Subsurface Weight',.119 if exposed else .145)
 connect(t,b,'Subsurface Scale',.00248)
 return col
