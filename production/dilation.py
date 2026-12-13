"""Follow contraction and extension of the living surface and of the knit.
The signal comes from the deformed mesh, independent of the camera and lights.
"""
from splash import start_nodes,output,store_attr,named,axes
from finishes import *
from onlookers import actor,current
from damask import weight
REST='Area at rest • m²'
STR='Skin and knit • change in area'
SUPPORT='The high platform • change of area'
PRESENT=[(1,0.),(749,0.),(772,1.),(892,1.),(931,0.),(1441,0.)]
TARGETS=[444,556,557,558,559,560,581,582,583,584]
def signal():
 g,src=start_nodes(SUPPORT)
 src.node.location=(-765,792)
 a=node(g,'GeometryNodeInputMeshFaceArea',-2100,404)
 b=named(g,REST,-2127,172)
 safe=calc(g,'MAXIMUM',b,.000000001,x=-1852,y=165)
 dil=calc(g,'DIVIDE',a,safe,x=-1552,y=363)
 bounded=calc(g,'MAXIMUM',dil,.52,x=-1281,y=362)
 logx=calc(g,'LOGARITHM',bounded,2.7182818,x=-990,y=326)
 comp=calc(g,'MINIMUM',logx,.537,x=-696,y=371)
 face=node(g,'GeometryNodeFieldOnDomain',-424,396,data_type='FLOAT',domain='FACE')
 connect(g,face,'Value',comp)
 pin=node(g,'GeometryNodeFieldOnDomain',-197,415,data_type='FLOAT',domain='POINT')
 connect(g,pin,'Value',face)
 blur=node(g,'GeometryNodeBlurAttribute',70,349,data_type='FLOAT')
 connect(g,blur,'Value',pin);connect(g,blur,'Iterations',1);connect(g,blur,'Weight',.758)
 dest=store_attr(g,src,STR,blur,414,831)
 output(g,dest,783,704)
 assert all(l.is_valid for l in g.links)
 return g
def rest(mesh):
 if REST in mesh.attributes:return
 val=np.empty(len(mesh.polygons),'f')
 mesh.polygons.foreach_get('area',val)
 assert np.isfinite(val).all() and val.mean()>1.e-6
 a=mesh.attributes.new(REST,'FLOAT','FACE');a.data.foreach_set('value',val)
def transfer(wool=False):
 title='On the high walk • '+('damp worsted' if wool else 'sunlight on wet skin')
 t=bpy.data.node_groups.new(title,'ShaderNodeTree')
 for name,typ in [('Color','Color'),('Roughness','Float'),('Specular','Float'),('Film','Float'),('Relief','Vector')]:
  for direction in ['INPUT','OUTPUT']:t.interface.new_socket(name=name,in_out=direction,socket_type='NodeSocket'+typ)
 t.interface.new_socket(name='Tint',in_out='INPUT',socket_type='NodeSocketColor')
 entry=node(t,'NodeGroupInput',-1191,1895)
 out=node(t,'NodeGroupOutput',1238,1567)
 w=weight(t,PRESENT,-3574,1832)
 w.node.label='The upper board comes into view'
 att=node(t,'ShaderNodeAttribute',-3574,1174,attribute_name=STR)
 area=att.outputs['Fac']
 tex=node(t,'ShaderNodeTexCoord',-3774,628)
 p=vec(t,'MULTIPLY',tex.outputs['Generated'],(1.085,.442,1.72),-3514,727)
 q=vec(t,'MULTIPLY',p,(.833,1.22,1.39) if wool else (1.,1.,.646),-3297,766)
 if wool:
  # A narrow line of tension runs diagonally from the strap to the side seam.
  grain=noise(t,p,27.87,2.31,.594,-3232,-186)
  v=vec(t,'SCALE',grain.outputs['Color'],.01153,-2898,-124)
  skew=vec(t,'ADD',p,v,-2647,318)
  coarse=vec(t,'MULTIPLY',skew,(1.04,.98,.164),-2383,332)
  # Raised fibres stand up in the relaxed gaps, flatten on the shoulder.
  dent=noise(t,coarse,115.81,3.41,.571,-2093,302)
  crease=calc(t,'MULTIPLY_ADD',dent,.61,grain,x=-1752,y=176)
  relief=calc(t,'MULTIPLY_ADD',area,1.298,crease,x=-1294,y=64)
  zone=ramp(t,area,[(0.,(.834,.84,.856)),(.217,(1.06,1.057,1.069)),(.419,(1.167,1.136,1.117))],-1868,1230,'EASE')
  warm=calc(t,'MULTIPLY_ADD',area,.648,.93,x=-2093,y=783)
  tint=rgb(t,'MULTIPLY',zone,warm,.413,-1422,1104)
  local=calc(t,'MULTIPLY_ADD',grain,.332,.824,x=-1403,y=531)
  mask=rgb(t,'MULTIPLY',local,tint,.821,-1091,1123)
  drough=calc(t,'MULTIPLY_ADD',area,-.268,.022,x=-950,y=396)
  hp=calc(t,'MULTIPLY_ADD',dent,.37,.711,x=-1331,y=-369)
  film=calc(t,'MULTIPLY_ADD',area,.476,hp,x=-837,y=46)
  spec=calc(t,'MULTIPLY_ADD',area,.334,.858,x=-581,y=-182)
  amt=calc(t,'MULTIPLY_ADD',area,-.371,.521,x=-677,y=-494)
  dist=.00352
 else:
  # Distinct spatial scales for diffuse pigmentation, the oil film and fine whorls.
  freckle=noise(t,q,127.49,3.142,.617,-2851,301)
  grain=noise(t,p,18.521,3.772,.59,-2837,759)
  twirl=noise(t,q,56.39,3.334,.616,-2833,-112)
  bleed=calc(t,'MULTIPLY_ADD',freckle,.827,grain,x=-2391,y=618)
  d=calc(t,'MULTIPLY_ADD',bleed,.612,-.049,x=-2096,y=783)
  pigment=ramp(t,d,[(.234,(.61,.402,.341)),(.399,(.929,.831,.793)),(.509,(1.,1.,1.)),(.648,(1.112,1.143,1.183)),(.866,(.85,.86,.85))],-1732,689,'EASE')
  # Vascular colour appears warmer on shortened skin, more neutral on
  # extension. Lighting and the deformation field vary independently.
  z=calc(t,'MULTIPLY_ADD',area,1.414,.441,x=-2177,y=1248)
  wash=ramp(t,z,[(0.,(.912,.706,.694)),(.368,(1.,.963,.942)),(.522,(1.,1.,1.)),(1.,(1.067,1.133,1.141))],-1766,1201,'B_SPLINE')
  mask=rgb(t,'MULTIPLY',wash,pigment,.882,-1288,1022)
  blot=calc(t,'MULTIPLY_ADD',twirl,.526,grain,x=-2312,y=-111)
  glints=ramp(t,blot,[(.441,.163),(.723,.282),(.876,.573),(1.,1.246)],-1813,-78,'EASE')
  film=calc(t,'MULTIPLY_ADD',area,.233,glints,x=-1238,y=45)
  spec=calc(t,'MULTIPLY_ADD',glints,.342,.525,x=-968,y=-139)
  cr=calc(t,'MULTIPLY_ADD',blot,-.249,.255,x=-1376,y=-354)
  drough=calc(t,'MULTIPLY_ADD',area,-.144,cr,x=-804,y=432)
  relief=calc(t,'MULTIPLY_ADD',twirl,.611,freckle,x=-1832,y=-513)
  amt=calc(t,'MULTIPLY_ADD',area,-.092,.203,x=-851,y=-524)
  dist=.000922
 tint=rgb(t,'MULTIPLY',mask,entry.outputs['Tint'],1.,-442,1173)
 colour=rgb(t,'MULTIPLY',entry.outputs['Color'],tint,w,159,1748)
 connect(t,out,'Color',colour)
 rough=calc(t,'MULTIPLY_ADD',drough,w,entry.outputs['Roughness'],x=441,y=1412)
 connect(t,out,'Roughness',rough)
 for j,(name,fac) in enumerate([('Specular',spec),('Film',film)]):
  dv=calc(t,'SUBTRACT',fac,1.,x=-387,y=674-279*j)
  ratio=calc(t,'MULTIPLY_ADD',w,dv,1.,x=64,y=693-312*j)
  scale=calc(t,'MULTIPLY',ratio,entry.outputs[name],x=623,y=925-246*j)
  connect(t,out,name,scale)
 n0=calc(t,'MULTIPLY',amt,w,x=-317,y=-235)
 n=bump(t,relief,dist,n0,533,286,entry.outputs['Relief'])
 connect(t,out,'Relief',n)
 assert all(l.is_valid for l in t.links)
 return t
def getmat(o,k,fac,bank):
 skin=fac=='skin';cl=0
 for a in o.material_slots:
  m=a.material
  if m is None or (('close view' not in m.name) if skin else ('jersey' not in m.name)):continue
  assert a.link=='OBJECT' and m.users==1,(m.name,m.users)
  t=m.node_tree
  tint=(.951,.966,.979)
  if skin:
   tint={444:(.924,.887,.874),556:(.801,.815,.789),557:(.873,.923,.942),558:(1.024,.963,.941),559:(.846,.883,.846),560:(.935,.922,.945)}.get(k,(.903,.884,.89))
  elif k==444:tint=(1.137,1.18,1.22)
  for b in list(t.nodes):
   if b.type!='BSDF_PRINCIPLED':continue
   x,y=b.location
   q=node(t,'ShaderNodeGroup',x,y,node_tree=bank)
   q.width=204
   for name,slot in [('Color','Base Color'),('Roughness','Roughness'),('Film','Coat Weight'),('Specular','Specular IOR Level'),('Relief','Normal')]:
    sock=b.inputs[slot]
    if name=='Relief' and not sock.is_linked:
     connect(t,q,name,node(t,'ShaderNodeNewGeometry',x-341,y-549).outputs['Normal'])
    else:connect(t,q,name,current(sock))
    connect(t,b,slot,q.outputs[name])
   connect(t,q,'Tint',tint);b.location.x=x+339
   cl+=1
  for e in list(t.nodes):
   if e.type in ('MIX_SHADER','OUTPUT_MATERIAL'):e.location.x+=339
 assert cl>=1,(o.name,fac)
 return cl
def apply(sc):
 geo=signal()
 skin=transfer();cloth=transfer(True)
 info={}
 for k in TARGETS:
  o=actor(sc,k)
  rest(o.data)
  mo=o.modifiers.new('Surface stretch','NODES');mo.node_group=geo
  info[k]=getmat(o,k,'skin',skin),getmat(o,k,'cloth',cloth)
  o['Knitted cloth and skin']='Face areas after the final shoulder, finger and wrist motion are compared to their neutral values. The resulting field modulates the warm tones, damp sheen and relief.'
 return info
