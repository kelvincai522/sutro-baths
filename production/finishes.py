from studio import *
from types import SimpleNamespace
M=SimpleNamespace()
def mat(name,clr='#999999'):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgba(clr)
 t=m.node_tree;t.nodes.clear();return m,t
def node(t,typ,x=0,y=0,**kwargs):
 a=t.nodes.new(typ);a.location=(x,y)
 for k,v in kwargs.items():setattr(a,k,v)
 return a
def connect(t,b,i,v):
 if v is None:return
 s=b.inputs[i] if not isinstance(i,bpy.types.NodeSocket) else i
 if isinstance(v,bpy.types.NodeSocket):t.links.new(v,s)
 elif isinstance(v,bpy.types.Node):t.links.new(v.outputs[0],s)
 else:
  if s.type=='RGBA':v=rgba(v)
  s.default_value=v
def calc(t,op,a,b=None,c=None,x=-250,y=0):
 z=node(t,'ShaderNodeMath',x,y,operation=op)
 for i,v in enumerate((a,b,c)):connect(t,z,i,v)
 return z.outputs[0]
def vec(t,op,a,b,x=-250,y=0):
 z=node(t,'ShaderNodeVectorMath',x,y,operation=op)
 connect(t,z,0,a);connect(t,z,3 if op=='SCALE' else 1,b)
 return z.outputs[1 if op in ['DOT_PRODUCT','DISTANCE','LENGTH'] else 0]
def rgb(t,op,a,b,f=1,x=-200,y=150,clamp=False):
 z=node(t,'ShaderNodeMixRGB',x,y,blend_type=op,use_clamp=clamp)
 for i,v in enumerate((f,a,b)):connect(t,z,i,v)
 return z.outputs[0]
def ramp(t,d,stops,x=-420,y=100,interp='LINEAR'):
 r=node(t,'ShaderNodeValToRGB',x,y);r.color_ramp.interpolation=interp
 el=r.color_ramp.elements;el.remove(el[1]);el[0].position=stops[0][0];el[0].color=rgba(stops[0][1])
 for pos,c in stops[1:]:el.new(pos).color=rgba(c)
 connect(t,r,0,d)
 return r.outputs[0]
def noise(t,coord,sc=1,det=3,rough=.55,x=-700,y=-150,w=None):
 n=node(t,'ShaderNodeTexNoise',x,y,noise_dimensions='3D' if w is None else '4D')
 for k,v in zip(['Vector','Scale','Detail','Roughness','W'],(coord,sc,det,rough,w)):connect(t,n,k,v)
 return n
def bump(t,h,d=.01,s=.25,x=0,y=-300,normal=None):
 b=node(t,'ShaderNodeBump',x,y)
 for k,v in [('Strength',s),('Distance',d),('Height',h),('Normal',normal)]:connect(t,b,k,v)
 return b.outputs['Normal']
def imagefile(path,data=False):
 im=bpy.data.images.load(str(path),check_existing=True)
 if data:im.colorspace_settings.name='Non-Color'
 return im
def tex(t,path,v=None,box=False,data=False,x=-680,y=0,interp='Linear'):
 im=imagefile(path,data)
 a=node(t,'ShaderNodeTexImage',x,y,image=im,interpolation=interp)
 if box:a.projection='BOX';a.projection_blend=.07
 connect(t,a,0,v)
 return a
def mix(t,f,a,b,x=370,y=100):
 s=node(t,'ShaderNodeMixShader',x,y)
 for i,v in enumerate([f,a,b]):connect(t,s,i,v)
 return s
def color_shader(t,kind,col,x=0,y=0):
 b=node(t,'ShaderNodeBsdf'+kind,x,y);connect(t,b,0,col);return b
def finish(t,s,vol=None,x=700,y=120):
 typ='ShaderNodeOutputWorld' if isinstance(t.id_data,bpy.types.World) else 'ShaderNodeOutputMaterial'
 a=node(t,typ,x,y);connect(t,a,'Surface',s);connect(t,a,'Volume',vol)
 return a
def bsdf(t,c,rough=.5,met=0,normal=None,coat=0,spec=.5,emit=None,power=1,x=180,y=180):
 p=node(t,'ShaderNodeBsdfPrincipled',x,y)
 for k,v in [('Base Color',c),('Roughness',rough),('Metallic',met),('Normal',normal),('Coat Weight',coat),('Coat Roughness',.14),('Specular IOR Level',spec),('Emission Color',emit),('Emission Strength',power if emit is not None else 0)]:connect(t,p,k,v)
 return p
def basic(name,c,rough=.45,met=0,**kw):
 m,t=mat(name,c);p=bsdf(t,c,rough,met,**kw);finish(t,p);return m
def photo(name,k,tint,s=1,rough=.5,power=.15,fac=.72,lum=1,metal=0,coat=0,uv=False,wear=.15):
 # Tone the albedo while retaining grain and registered microrelief
 m,t=mat(name,tint)
 m['metre_uv']=True;uv=True
 pos=node(t,'ShaderNodeTexCoord',-1420,25).outputs['UV' if uv else 'Object']
 v=vec(t,'SCALE',pos,1/s,-1200,25)
 def source(key,y):return tex(t,ASSETS/'ph'/(k+'_'+key+'.jpg'),v,not uv,key!='Diffuse',-970,y)
 diff=source('Diffuse',490)
 col=rgb(t,'MULTIPLY',diff,scale(tint,lum),1,-600,435)
 col=rgb(t,'MIX',tint,col,fac,-345,435)
 if wear:
  nn=noise(t,pos,.93,3,.56,-945,830)
  col=rgb(t,'MULTIPLY',col,ramp(t,nn,[(.24,1-wear),(.58,1.06),(.77,1+wear)],-630,810),1,-80,425)
 rr=source('Rough',75)
 roughtex=calc(t,'MULTIPLY_ADD',rr,.26,rough-.155,x=-450,y=50)
 n=source('nor_gl',-250)
 if uv:
  nn=node(t,'ShaderNodeNormalMap',-440,-220)
  nn.inputs['Strength'].default_value=power;connect(t,nn,'Color',n);normal=nn.outputs[0]
 else:
  # Box projection has no UV tangents. A small height relief uses registered luminance.
  normal=bump(t,diff,.016,power,-140,-210);t.nodes.remove(n)
 p=bsdf(t,col,roughtex,metal,normal,coat)
 finish(t,p)
 return m
def grained(name,c,rough=.44,met=0,amount=.27,sc=4,co=.1,d=.006,power=.28):
 m,t=mat(name,c);p=node(t,'ShaderNodeTexCoord',-1250,100).outputs['Object']
 a=noise(t,p,sc,3,.66,-1000,290)
 col=ramp(t,a,[(.2,scale(c,1-amount)),(.53,c),(.72,scale(c,1+amount))],-670,375)
 b=noise(t,p,sc*17,2,.56,-650,-150)
 rou=calc(t,'MULTIPLY_ADD',b,.2,rough-.1,x=-230,y=50)
 n=bump(t,b,d,power,-230,-120)
 finish(t,bsdf(t,col,rou,met,n,co));return m
def image_mat(name,path,rough=.5,emit=0,metal=0,normal=False,alpha=False,tint=None):
 m,t=mat(name);im=tex(t,path,None,False,False,-650,130)
 c=im.outputs[0] if not tint else rgb(t,'MULTIPLY',im,tint,1,-280,245)
 n=bump(t,im,.0018,.35,-230,-100) if normal else None
 p=bsdf(t,c,rough,metal,n,emit=c if emit else None,power=emit)
 if alpha:p=mix(t,im.outputs['Alpha'],color_shader(t,'Transparent',1,30,-390),p,530,180)
 finish(t,p,x=810)
 return m
def lit(name,c,power=3):
 m,t=mat(name,c);e=node(t,'ShaderNodeEmission',70,100)
 connect(t,e,'Color',c);connect(t,e,'Strength',power);finish(t,e)
 m.cycles.emission_sampling='NONE'
 return m
def glass(name,c,shading=.8,haze=.2):
 m,t=mat(name,'#bad4d4')
 pos=node(t,'ShaderNodeTexCoord',-1480,50).outputs['Object']
 n=noise(t,pos,1.4,4,.65,-1250,50);n2=noise(t,pos,15,3,.66,-1250,-270)
 form=ramp(t,n,[(.1,.7),(.45,.93),(.72,1)],-975,170)
 color=rgb(t,'MULTIPLY',c,form,.84,-690,170)
 a=color_shader(t,'Transparent',color,-390,305)
 b=bsdf(t,scale(c,.72),.39,.16,bump(t,n2,.01,.21,-395,-315),spec=.36,x=-95,y=130)
 f=node(t,'ShaderNodeFresnel',-655,-180);f.inputs[0].default_value=1.48
 fr=calc(t,'MULTIPLY_ADD',f,.58,haze,x=-345,y=-50)
 mix1=mix(t,fr,a,b,195,330)
 sh=color_shader(t,'Transparent',scale(c,shading),240,-25)
 ray=node(t,'ShaderNodeLightPath',60,740)
 finish(t,mix(t,ray.outputs['Is Shadow Ray'],mix1,sh,475,320),x=710)
 return m
def populate():
 M.iron=photo('01 · Deep petrol | japanned iron','blue_metal_plate','#294442',1.5,.35,.28,.59,7,.42,.24)
 M.steel=grained('01 · Wrought straps','#142928',.33,.53,.42,6,.15)
 M.edge=grained('01 · Column flanges','#4f6459',.36,.42,.44,8,.17)
 M.bolts=basic('01 · Hammered heads','#6e7462',.34,.67)
 M.black=basic('01 · Blackened wire','#192427',.37,.5)
 M.cream=photo('01 · Oyster shell | roof enamel','white_plaster_02','#e5d8b2',1.25,.4,.19,.54,1.75,.12,.15)
 M.roof=grained('01 · Mist green | steel arches','#77887d',.38,.32,.45,3,.2)
 M.oxide=grained('01 · Roof flanges','#466363',.36,.44,.3,3,.12)
 M.sash=grained('01 · Window sashes','#968975',.47,.16,.4,3)
 M.foam=basic('01 · Putty','#d3d5c3',.39,.12)
 M.glass=[glass('02 · Rolled sheet | '+str(i+1),c,s,h) for i,(c,s,h) in enumerate([((.87,.94,.93),.84,.19),((.91,.95,.97),.88,.10),((.8,.9,.93),.79,.25),((.98,.94,.86),.84,.18),((.72,.85,.86),.75,.32)])]
 M.window=glass('02 · Frosted ocean windows',(.88,.97,1),.86,.26)
 M.blueglass=glass('02 · Cobalt margin',(.14,.42,.73),.73,.14)
 M.amberglass=glass('02 · Amber margin',(.91,.5,.15),.86,.1)
 M.wall=photo('03 · Warm limewash','painted_plaster_wall','#d8be93',2.61,.63,.25,.53,2.06)
 M.pane=grained('03 · Sage wall boards','#8b9c90',.51,0,.3,5)
 M.pale=grained('03 · Buttercream siding','#e2c89c',.43,0,.35,4)
 M.plinth=photo('03 · Portland cement | footing','concrete_wall_007','#c1b197',2.5,.64,.52,.86,2.55)
 M.plaster=photo('03 · Salt weathered fascia','concrete_layers_02','#b5b397',1.72,.53,.52,.76,3.1)
 M.trim=grained('03 · Ivory enamel woodwork','#f5e4c6',.39,.02,.26,5,.21)
 M.bottle=grained('03 · Pool rail green','#276466',.33,.17,.37,6,.23)
 M.door=grained('03 · Bottle green shutters','#304e49',.47,0,.5,3,.21)
 M.dark=basic('03 · Recesses','#162023',.48)
 M.win=basic('03 · Dark window glass','#243a38',.12,.58,coat=.46)
 M.litwin=basic('03 · Lamplight in the rooms','#985227',.24,.38,emit='#ffa457',power=1.18)
 M.walnut=photo('04 · Oiled mahogany','dark_wood','#8c5430',1.95,.31,.17,.53,6,.02,.36)
 M.cedar=photo('04 · Sawn cedar','fine_grained_wood','#b88452',1.4,.43,.29,.78,7.4,0,.14)
 M.picket=grained('04 · Ochre balusters','#bc976a',.45,.03,.26,6,.17)
 M.joist=photo('04 · Dark timbers | brine','rough_wood','#5c4432',1.1,.37,.32,.76,4.1,0,.24)
 M.boards=[]
 for j,c in enumerate(['#9d6b44','#805236','#b0774a','#9a5930','#865533','#aa7042']):
  M.boards.append(photo('04 · Wet redwood | '+str(j+1),'fine_grained_wood',c,1.2,.26,.27,.78,8.2,0,.51,True,.33))
 M.drywood=photo('04 · Gallery floor','wood_floor_deck','#c0a378',2.05,.46,.31,.66,3.85,0,.12)
 M.gold=grained('05 · Lacquered brass','#d79b4f',.245,.82,.34,7,.22,.002,.11)
 M.bright=basic('05 · Polished brass','#f3c384',.188,.87,coat=.24)
 M.copper=grained('05 · Aged copper','#a9633b',.31,.69,.44,6)
 M.silver=basic('05 · Nickel plate','#ece7d9',.22,.85)
 M.brass=grained('05 · Sheet brass | slide beds','#db9352',.205,.72,.27,4,.5,.001,.16)
 M.paint=grained('05 · Warm white | pipes','#e4e0c8',.34,.18,.24,8,.32)
 M.red=grained('05 · Signal vermilion','#be3c22',.42,.04,.38,7)
 M.hemp=grained('05 · Manila rope','#b39870',.65,0,.51,13,0,.01,.55)
 M.ring=grained('05 · Canvas life buoys','#fff4d9',.56,0,.32,11,.03)
 M.light=lit('06 · Opaline lamp glow','#ffd399',4.4)
 M.strong=lit('06 · Filament','#ffba62',31)
 M.lamp=grained('06 · Vitreous enamel shade','#1b4941',.22,.31,.25,9,.5)
 M.lampback=basic('06 · White reflector','#e3ddc6',.33,.12,emit='#ffb763',power=.81)
 M.earth=basic('07 · Soil','#251d17',.95)
 M.terra=grained('07 · Hand-thrown clay','#b56a42',.58,0,.4,6)
 M.rock=photo('07 · Grotto basalt','mossy_rock','#534832',3.35,.49,.4,.87,3.75,0,.14)
 M.leaves=[]
 for c in ['#38572b','#4e682d','#2b4a25','#436438','#1d402d','#829043']:
  m,t=mat('07 · Palm | '+c,c)
  p=bsdf(t,c,.405,0,coat=.15);a=color_shader(t,'Translucent',scale(c,1.7),175,-300)
  finish(t,mix(t,.19,p,a,445,145));M.leaves.append(m)
 log('Finish library prepared')
