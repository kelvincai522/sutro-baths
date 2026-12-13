"""Blend backwash and damp sand by measuring a local water column, in metres."""
from pathlib import Path
def update(name,changes):
 path=Path(__file__).parent/(name+'.py')
 old=path.with_name(name+'-Strand.py')
 if not old.exists():old.write_text(path.read_text())
 src=old.read_text()
 for a,b in changes:
  assert a in src,(name,a)
  src=src.replace(a,b)
 path.write_text(src)
update('boil',[
 (" attr(o.data,'Water colour'",""" z0=np.load(GROUND/'beach-datum.npy')
 assert z0.shape==xx.shape
 attr(o.data,'Shore datum','FLOAT',z0.ravel())
 attr(o.data,'Water colour'"""),
 (' # Residual bubbles are still visible',''' # Measure the local water column. Within a few centimetres of the
 # strand it breaks into small fingers with a narrow line of froth and
 # a disc of clear water running up the beach in advance of the foam.
 bed=node(t,'ShaderNodeAttribute',-2346,3678,attribute_name='Shore datum').outputs['Fac']
 level=split(t,v,-2377,3377)[2]
 column=calc(t,'SUBTRACT',level,bed,x=-2092,y=3609)
 sandrip=noise(t,v,2.16,4.813,.629,-2153,3063)
 rip=calc(t,'MULTIPLY_ADD',sandrip,.284,-.145,x=-1734,y=3333)
 wave=calc(t,'MULTIPLY_ADD',tiny,.134,-.063,x=-1476,y=3026)
 bias=calc(t,'ADD',wave,rip,x=-1182,y=3204)
 finger=calc(t,'MULTIPLY_ADD',bias,.616,column,x=-864,y=3554)
 line=smooth(t,finger,-.012,.073,1.,0.,-267,3691)
 filmedge=smooth(t,finger,.035,.248,.623,.0,26,3193)
 ebb=calc(t,'MULTIPLY',filmedge,key,x=242,y=3238)
 grit=smooth(t,fac,.61,1.348,.482,1.13,-284,2782)
 edge=calc(t,'MULTIPLY',ebb,grit,x=611,y=3024)
 loss=calc(t,'SUBTRACT',1.,edge,x=818,y=2913)
 opacity=calc(t,'MULTIPLY',opacity,loss,x=1173,y=2402)
 # Residual bubbles are still visible'''),
 (" shadow=mix(t,tr1,p0,raypass,2358,838)",""" shadow=mix(t,tr1,p0,raypass,2358,838)
 vanish=calc(t,'MULTIPLY',line,key,x=1143,y=3682)
 clear0=color_shader(t,'Transparent',(.984,.996,1.),2059,2691)
 shadow=mix(t,vanish,shadow,clear0,2503,1851)"""),
 ('-.533,.057,-193,2552)','-.584,.034,-193,2552)'),
 ('ridges,4.621,.264','ridges,4.372,.201')
 ])
update('outcrop',[
 (" v1=bump(t,a,.146 if flag",''' if not flag:
  # A specular veil of fresh seawater lies over the darker sand. This
  # falls away at the highest runup and across the drains left by the ebb.
  strand=damp(t,v,.174,1.778,-1289,-2407)
  soaked=calc(t,'MULTIPLY',strand,sand,x=-964,y=-2357)
  ripple=noise(t,v,2.069,3.872,.641,-1383,-3024)
  edge=smooth(t,ripple,.278,.836,.417,1.,-1016,-3004)
  satin=calc(t,'MULTIPLY',soaked,edge,x=-694,y=-2311)
  film=calc(t,'MULTIPLY_ADD',satin,.711,film,x=-417,y=-2245)
  rough=calc(t,'MULTIPLY_ADD',satin,-.195,rough,x=-537,y=-3167)
  skin=rgb(t,'MULTIPLY',skin,(1.228,1.112,1.094),sand,-330,1991)
 v1=bump(t,a,.146 if flag'''),
 (" connect(t,s,'Coat Roughness',.279)",""" connect(t,s,'Coat Roughness',.279 if flag else calc(t,'MULTIPLY_ADD',satin,-.197,.279,x=-117,y=-2665))""")
 ])
