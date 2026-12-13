"""The Pacific and low dark outcrops, glimpsed through a film of salt on the west elevation."""
from finishes import *
from surface import prop_time
EXT='01   Glasshouse • outside the west windows'
def spindrift():
 m,t=mat('Pacific • over the breakwater','#8aa4a3')
 p=node(t,'ShaderNodeNewGeometry',-1883,434).outputs[0]
 a=vec(t,'MULTIPLY',p,(.158,.066,.192),-1609,416)
 v=node(t,'ShaderNodeVectorMath',-1456,184,operation='ADD')
 connect(t,v,0,a);prop_time(v.inputs[1],(0.,0.,0.),(-21.74,-1.74,0.))
 n=noise(t,v,.397,3.7,.61,-1263,52,w=.0)
 prop_time(n.inputs['W'],0.,2.583)
 n2=noise(t,v,3.175,3.04,.62,-1254,-373,w=.0)
 prop_time(n2.inputs['W'],0.,8.735)
 q=calc(t,'MULTIPLY_ADD',n,.671,calc(t,'MULTIPLY',n2,.329,x=-970,y=-198),x=-797,y=124)
 c=ramp(t,q,[(0.,(.35,.59,.657)),(.325,(.501,.791,.85)),(.535,(.818,1.203,1.246)),(.613,(1.01,1.44,1.514)),(.647,(1.92,2.232,2.32)),(.68,(3.43,3.86,3.91)),(1.,(4.3,4.5,4.48))],-603,234)
 d=vec(t,'LENGTH',vec(t,'ADD',p,(0,-51,0),-1414,702),None,-1206,753)
 ff=ramp(t,calc(t,'MULTIPLY',d,.0031,x=-921,y=815),[(.005,.025),(.126,.17),(.435,.668),(1.,1.)],-625,779)
 sky=rgb(t,'MIX',c,(3.53,4.17,4.98),ff,-154,606)
 st=node(t,'ShaderNodeEmission',90,422)
 connect(t,st,'Color',sky);connect(t,st,'Strength',1.316)
 normal=bump(t,n2,.112,.93,-473,-218,bump(t,n,.762,.97,-741,-360))
 gl=bsdf(t,(.055,.181,.241),.214,.456,normal=normal,coat=.413,x=16,y=14)
 main=mix(t,.179,st,gl,350,186)
 finish(t,main);m.cycles.emission_sampling='NONE'
 return m
def seaglass(j):
 tint=[(.794,.918,.951),(.886,.987,.997),(.825,.957,.922),(.904,.946,.99)][j]
 m,t=mat('Mist and crystallized salt • pane %d'%(j+1),'#a5babe')
 p=node(t,'ShaderNodeNewGeometry',-1833,36).outputs['Position']
 # The moisture is denser towards the putty at the bottom of each light.
 uv=node(t,'ShaderNodeTexCoord',-1781,524).outputs['UV']
 sep=node(t,'ShaderNodeSeparateXYZ',-1541,566);connect(t,sep,0,uv)
 rim=ramp(t,sep.outputs['Y'],[(0.,.97),(.02,.836),(.087,.312),(.234,.037),(.863,.034),(.981,.24),(1.,.74)],-1285,645)
 grain=noise(t,p,5.748,4.5,.663,-1237,-138)
 streak=noise(t,vec(t,'MULTIPLY',p,(1.,11.748,.732),-1522,-642),1.46,3.76,.639,-1207,-639)
 salt=noise(t,p,.522,4.74,.59,-1542,56)
 wet=calc(t,'MULTIPLY_ADD',grain,.713,calc(t,'MULTIPLY',rim,.372,x=-869,y=445),x=-567,y=503)
 grime=calc(t,'MULTIPLY_ADD',streak,.543,wet,x=-363,y=437)
 a0=ramp(t,grime,[(.12,.974),(.484,.967),(.762,.838),(.895,.659),(.999,.398)],-91,547)
 a1=rgb(t,'MULTIPLY',tint,a0,1,252,522)
 base=color_shader(t,'Transparent',a1,454,512)
 haze=calc(t,'MULTIPLY_ADD',salt,.262,[.22,.04,.11,.135][j],x=-925,y=95)
 dirty=calc(t,'MULTIPLY_ADD',rim,.414,haze,x=-533,y=43)
 nm=bump(t,streak,.0086,.231,-693,-542)
 enamel=bsdf(t,scale(tint,.81),.358,.197,bump(t,grain,.019,.342,-329,-436,nm),spec=.39,emit=scale(tint,1.37),power=.324,x=99,y=31)
 f=node(t,'ShaderNodeFresnel',-318,62);f.inputs[0].default_value=1.481
 haze=calc(t,'MULTIPLY_ADD',f,.579,dirty,x=-97,y=105)
 front=mix(t,haze,base,enamel,702,294)
 shade=color_shader(t,'Transparent',scale(tint,.866),711,663)
 lp=node(t,'ShaderNodeLightPath',748,1289)
 finish(t,mix(t,lp.outputs['Is Shadow Ray'],front,shade,996,435),x=1232)
 m.cycles.emission_sampling='NONE'
 return m
def seaward():
 r=random.Random(80427);u=r.uniform
 b=B('Sea • southern arm to Lands End',EXT)
 b.flat(-3100,-.325,-3420,3420,-2.74,spindrift())
 o=b.finish();o.visible_shadow=False;o.visible_diffuse=False
 # The actual headland and the revetment are outside the principal scene.
 # Here only their elevation through the west glazing matters.
 m=grained('Pacific • basalt through low sea mist','#4e5751',.684,.025,.74,1.53,.07,.378,.635)
 t=m.node_tree
 pbr=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
 connect(t,pbr,'Emission Color',(.374,.537,.572));connect(t,pbr,'Emission Strength',.87)
 b=B('Land’s End • surf rocks',EXT)
 def cliff(x,y,z,sx,sy,sz):
  with b.at((x,y,z),rv(u(-.28,.3))@ry(u(-.52,.49))@rx(u(-.28,.21))):
   base=[u(.736,1.27) for q in range(13)]
   j=0
   ring=[]
   for a,rad0 in [(-1.1,.81),(-.313,1.044),(.477,.861),(.741,.591),(.976,.206),(.994,.013)]:
    pts=[]
    for k,(px,py) in enumerate(circle(13)):
     gain=rad0*base[k]*u(.837,1.184)
     pts.append((px*sx*gain,py*sy*gain,(a+u(-.069,.061))*sz))
    ring.append(pts+[pts[0]])
   b.grid(ring,m,sm=False)
 for y in np.arange(-37.,116.,1.21):
  cliff(u(-12,-7),y,u(-1.873,-.865),u(1.,3.05),u(1.,2.422),u(1.33,2.11))
 for x0,y0,s0,h0 in [(-11,116,23,20),(-19,111,20,13),(-26,113,14,11),(-45,128,22,6),(-60,130,15,4),(-84,111,11,3),(-109,110,5,1.68),(-78,-31,16,9),(-91,-39,8,12),(-119,-48,11,6),(-126,-43,13,4),(-109,-26,4,3)]:
  cliff(x0,y0,-1.29,s0*.78,s0*1.16,h0)
  for j in range(18):
   rx0=u(-1.11,1.11);ry0=u(-.98,.91)
   h=h0*max(.16,1.13-.783*hypot(rx0,ry0))
   cliff(x0+rx0*s0,y0+ry0*s0,-2.948,s0*u(.12,.451),s0*u(.15,.471),h*u(.718,1.274)+.781)
 o=b.finish();o.visible_diffuse=False
