"""Generate the version of the western sea material exposed at the shallow pocket beach."""
from pathlib import Path
P=Path(__file__).resolve().parents[1]
s=(P/'harbour.py').read_text()
s=s[:s.index('def load(i)')]
s=s.replace('Pacific • wind, suspended matter and breaking waves','At the strand • returning bore')
s=s.replace(" v,n=geom(t)",""" v,n=geom(t)
 # Store the current waterline at the surface, and use the same
 # time field to recover the glistening stripe on the exposed fine sand.
 local=node(t,'ShaderNodeAttribute',-4542,3738,attribute_name='At the strand').outputs['Fac']
 def shore_mix(p,q,x,y):
  delta=calc(t,'SUBTRACT',q,p,x=x-196,y=y-195)
  return calc(t,'MULTIPLY_ADD',delta,local,p,x=x,y=y)
 bed=node(t,'ShaderNodeAttribute',-4102,3534,attribute_name='Shore datum').outputs['Fac']
 level=split(t,v,-4282,3111)[2]
 column=calc(t,'SUBTRACT',level,bed,x=-3774,y=3544)
 shallows=smooth(t,column,.052,1.111,1.,.04,-3552,3481)
 shore=shore_mix(shore,shallows,-3024,3414)""")
s=s.replace(" bed=node(t,'ShaderNodeAttribute',-2346,3678,attribute_name='Shore datum').outputs['Fac']\n level=split(t,v,-2377,3377)[2]\n column=calc(t,'SUBTRACT',level,bed,x=-2092,y=3609)\n","")
s=s.replace(" line=smooth(t,finger,.009,.108,1.,0.,-267,3691)",""" line0=smooth(t,finger,.009,.108,1.,0.,-267,3691)
 skin=calc(t,'MULTIPLY_ADD',bias,.039,column,x=-867,y=4119)
 ends=smooth(t,skin,.0007,.0087,1.,.0,-482,4167)
 line=shore_mix(line0,ends,302,3872)""")
s=s.replace(" opacity=calc(t,'MULTIPLY',opacity,loss,x=1173,y=2402)",""" opacity=calc(t,'MULTIPLY',opacity,loss,x=1173,y=2402)
 # Foam on the retreating sheet moves with the integrated local velocity.
 # The first few millimetres of water are clear and reflective.
 fleck=calc(t,'MULTIPLY_ADD',fac,.194,-.226,x=-451,y=5232)
 filo=calc(t,'MULTIPLY_ADD',tiny,.435,-.212,x=-432,y=5486)
 air=calc(t,'ADD',fleck,filo,x=-171,y=5552)
 streak=calc(t,'MULTIPLY_ADD',var,.512,air,x=38,y=5473)
 holes=calc(t,'MULTIPLY_ADD',streak,linv,film,x=257,y=5049)
 white0=calc(t,'MULTIPLY_ADD',live,.159,holes,x=501,y=5103)
 bubbles=smooth(t,white0,.153,1.036,.0,.949,743,5127)
 depth0=smooth(t,skin,.005,.064,.43,1.,792,4701)
 band=calc(t,'MULTIPLY',bubbles,depth0,x=1065,y=4843)
 base=calc(t,'MULTIPLY',band,active,x=1426,y=4681)
 opacity=shore_mix(opacity,base,1581,3997)""")
s=s.replace(' connect(t,p0,\'IOR\',1.333)',""" connect(t,p0,'IOR',1.333)
 slim=smooth(t,skin,.012,.189,1.,0.,2509,4157)
 film=calc(t,'MULTIPLY',slim,local,x=2736,y=3953)
 connect(t,p0,'Roughness',calc(t,'MULTIPLY_ADD',film,-.061,roughness,x=3002,y=4036))
 # The last clear tongue reflects the sky and lies flat against the strand.
 norm=rgb(t,'MIX',normal,n,calc(t,'MULTIPLY',film,.899,x=3089,y=3789),3345,3873)
 connect(t,p0,'Normal',norm)""")
s=s.replace(" vanish=calc(t,'MULTIPLY',line,key,x=1143,y=3682)",""" vanish=calc(t,'MULTIPLY',line,key,x=1143,y=3682)
 transmission=smooth(t,column,.027,.179,.931,.027,2426,3206)
 thin=calc(t,'MULTIPLY',local,transmission,x=2813,y=3229)
 glimpse=calc(t,'MULTIPLY',thin,clear,x=3089,y=3422)
 vanish=calc(t,'MAXIMUM',vanish,glimpse,x=3362,y=3117)""")
s=s.replace(" white=rgb(t,'MIX',(.31,.42,.445),(.881,.946,.964)"," white=rgb(t,'MIX',(.304,.411,.421),(.741,.856,.889)")
compile(s,'baywater.py','exec')
(P/'baywater.py').write_text(s)
