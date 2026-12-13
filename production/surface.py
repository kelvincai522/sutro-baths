"""Dispersive waves, underwater light transport and the water running in the seven flumes."""
from joinery import *
from spec import *
SEA='09   Water • surface waves and focused light'
EPS=.001
def prop_time(socket,start,end):
 socket.default_value=start;socket.keyframe_insert('default_value',frame=1)
 socket.default_value=end;socket.keyframe_insert('default_value',frame=1441)
 for fc in fcurves(socket.id_data):
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
def keep(t,n):
 for link in t.links:
  if link.to_node==n:return True
 return False
def wave_tex():
 m,t=mat('Saline • depth absorption and Fresnel','#1b96a3')
 geo=node(t,'ShaderNodeNewGeometry',-1670,150)
 lp=node(t,'ShaderNodeLightPath',-95,940)
 p=geo.outputs['Position']
 a=noise(t,p,3.44,2.7,.465,-1230,-180,w=0.)
 b=noise(t,p,14.25,2.39,.51,-1230,-592,w=0.)
 prop_time(a.inputs['W'],1.4,42.6);prop_time(b.inputs['W'],0,89.7)
 wash=node(t,'ShaderNodeAttribute',-1386,311,attribute_name='chop')
 q=calc(t,'MULTIPLY_ADD',wash.outputs['Fac'],.0218,.00336,x=-1129,y=331)
 n0=bump(t,b,q,.487,-862,-420)
 n1=bump(t,a,.0165,.69,-507,-155,n0)
 d=attr=node(t,'ShaderNodeAttribute',-1161,355,attribute_name='wash')
 stir=calc(t,'MULTIPLY_ADD',wash.outputs['Fac'],.049,.00862,x=-548,y=469)
 small=calc(t,'MULTIPLY_ADD',d.outputs['Fac'],.13,stir,x=-322,y=398)
 rough=calc(t,'ADD',small,.00366,x=-108,y=247)
 p=color_shader(t,'Glass',(.972,.994,.994),33,193)
 p.distribution='GGX'
 connect(t,p,'Roughness',rough);connect(t,p,'IOR',1.334);connect(t,p,'Normal',n1)
 sh=color_shader(t,'Transparent',(.685,.87,.863),72,432)
 from splash import filmfoam
 froth=filmfoam(t,p,attr.outputs['Fac'],geo.outputs['Position'],at=-409)
 mix1=mix(t,lp.outputs['Is Shadow Ray'],froth,sh,548,212)
 m.cycles.emission_sampling='NONE'
 a1=node(t,'ShaderNodeVolumeAbsorption',160,-260)
 connect(t,a1,'Color',(.214,.738,.819));connect(t,a1,'Density',float(sys.argv[sys.argv.index('absorb')+1]) if 'absorb' in sys.argv else .824)
 if 'scatter' in sys.argv:
  ss=node(t,'ShaderNodeVolumeScatter',163,-632)
  connect(t,ss,'Color',(.293,.861,.938));connect(t,ss,'Density',float(sys.argv[sys.argv.index('scatter')+1]));connect(t,ss,'Anisotropy',.253)
  vol=node(t,'ShaderNodeAddShader',549,-338)
  connect(t,vol,0,a1);connect(t,vol,1,ss)
 else:vol=a1
 finish(t,mix1,vol,x=825)
 return m
def floor_tex():
 m,t=mat('Pool walls • submerged lime and refracted sunlight','#67a99f')
 geo=node(t,'ShaderNodeNewGeometry',-1980,0);p=geo.outputs[0]
 q=vec(t,'SCALE',p,.17,-1780,285)
 a=noise(t,p,.905,2.8,.55,-1700,-100,w=0.)
 prop_time(a.inputs['W'],.3,23.3)
 n=vec(t,'SCALE',a.outputs['Color'],.091,-1370,100)
 v=vec(t,'ADD',q,n,-1190,435)
 b=noise(t,p,1.84,3,.514,-1650,-579,w=0.)
 prop_time(b.inputs['W'],1.,34.)
 n2=vec(t,'SCALE',b.outputs['Color'],-.052,-1280,-357)
 v2=vec(t,'ADD',vec(t,'SCALE',q,1.338,-1320,225),n2,-1060,85)
 im=tex(t,ART/'focus0.png',v,data=True,x=-922,y=565)
 im2=tex(t,ART/'focus1.png',v2,data=True,x=-916,y=173)
 pattern=calc(t,'ADD',im,im2,x=-579,y=311)
 cnv=calc(t,'MULTIPLY_ADD',pattern,4.52,.404,x=-375,y=295)
 mineral=tex(t,ASSETS/'ph'/'concrete_wall_007_Diffuse.jpg',vec(t,'SCALE',p,.31,-1240,-630),x=-897,y=-475)
 col=rgb(t,'MULTIPLY',mineral,(.715,1.48,1.948),1,-516,-116)
 col=rgb(t,'MULTIPLY',cnv,col,.817,-177,93)
 c2=rgb(t,'MULTIPLY',col,(.122,.618,.648),1,-119,-129)
 p1=bsdf(t,col,.613,.05,emit=c2,power=.218,x=200)
 finish(t,p1)
 m.cycles.emission_sampling='NONE'
 return m
def waterfield(spacing=.084,strength=1.0):
 log('Computing multi-directional wave spectrum')
 # Connected mesh with an unbroken corner in the L and dry space beneath the sun deck
 x=np.linspace(.107,46.952,round(46.845/spacing)+1,dtype='f')
 y=np.linspace(3.171,83.72,round(80.549/spacing)+1,dtype='f')
 xn,yn=len(x),len(y)
 xx,yy=np.meshgrid(x,y)
 ns=len(x)*len(y)
 a=np.arange(ns,dtype='i').reshape(yn,xn)
 t=a[:-1,:-1].ravel()
 fs=np.column_stack((t,t+1,t+1+xn,t+xn))
 v=np.column_stack((xx.ravel(),yy.ravel(),np.zeros(ns,'f')))
 perimeter=np.r_[a[0,:-1],a[:-1,-1],a[-1,:0:-1],a[:0:-1,0]]
 from splash import watermesh
 ns,fs,v=watermesh(x,y,a,ns,fs,v)
 low=v[perimeter].copy();low[:,2]=-3.32
 vv=np.concatenate((v,low),axis=0)
 t=np.arange(ns,len(vv),dtype='i')
 wall=np.column_stack((perimeter,t,np.roll(t,-1),np.roll(perimeter,-1)))
 # Horizontal underside beyond the basins
 if fs.shape[1]==3:wall=wall[:,[0,1,2,0,2,3]].reshape(-1,3)
 if 'seal' in sys.argv:
  if fs.shape[1]==4:
   wall=wall[:,[0,1,2,0,2,3]].reshape(-1,3)
   fs=fs[:,[0,1,2,0,2,3]].reshape(-1,3)
  low_index=len(vv)
  vv=np.vstack([vv,np.float32([23.,42.,-3.32])])
  bottom=np.column_stack([np.full(len(t),low_index,dtype='i'),np.roll(t,-1),t])
  wall=np.vstack((wall,bottom))
 ff=np.vstack((fs,wall))
 ob=fastmesh('Seawater • capillary ripples and gravity waves',vv,ff,sms=True,mat=[wave_tex()],co=SEA)
 ob['Notes']='Metre-space, 18 superposed quadrature components at 9 deep-water frequencies. No external simulation cache.'
 ob.shape_key_add(name='Slack water')
 keys=ob.data.shape_keys
 frames=np.arange(1,1445,3)
 pr=np.random.default_rng(204025)
 x=v[:,0];y=v[:,1]
 a=v[:,0]
 xygain=(.82+.18*np.sin(.25*x+.093*y)+.065*np.sin(.58*y-.41*x))
 xygain*=np.where((x>23.46)&(y>23.),.862,1.02)
 arr=vv.copy()
 for band,(l,amp) in enumerate([(4.72,.0097),(2.783,.0094),(1.679,.00914),(1.13,.00774),(.827,.00632),(.587,.0044),(.443,.00279),(.334,.00211),(.245,.00121)]):
  k=TAU/l
  omega=sqrt(9.81*k)*rand(.98,1.021)
  co=np.zeros(ns,dtype='f');si=co.copy()
  for j in range(7):
   ang=pr.uniform(-pi,pi)
   q=k*(x*cos(ang)+y*sin(ang))*pr.uniform(.965,1.04)+pr.uniform(0,TAU)
   co+=np.cos(q);si+=np.sin(q)
  for j,h in enumerate([co,si]):
   nm='λ %.2f m · '%l+['cos','sin'][j]
   key=ob.shape_key_add(name=nm,from_mix=False)
   key.slider_min=-1;key.slider_max=1
   arr[:ns,2]=h*(strength*amp/np.sqrt(7))*xygain
   key.data.foreach_set('co',arr.ravel())
   animate(keys,'key_blocks["'+nm+'"].value',frames,np.cos((frames-1)/24*omega-j*pi*.5))
 log(f'{ns:,} fluid vertices')
 return ob
def poolshell():
 b=B('Hydraulic cement • saltwater pool beds',SEA)
 m=floor_tex()
 b.quad((-.1,3.22,-1.487),(47,3.22,-1.487),(47,83.9,-2.75),(-.1,83.9,-2.75),m)
 for n,y in enumerate(DIVIDERS):
  b.flat(24.498,46.98,y, y+9.34 if n<5 else 83.6,[-1.23,-1.47,-1.675,-1.507,-1.234,-.978][n],m)
 b.finish()
def slide_water():
 m,t=mat('Toboggan runnels • moving film')
 xy=node(t,'ShaderNodeTexCoord',-1720,135).outputs['UV']
 v=vec(t,'MULTIPLY',xy,(.56,2.93,1),-1510,123)
 ani=node(t,'ShaderNodeVectorMath',-1234,132,operation='ADD')
 connect(t,ani,0,v)
 prop_time(ani.inputs[1],(.13,.1,0),(-112,.12,0))
 n=noise(t,ani,7,3,.64,-991,125)
 nm=bump(t,n,.0052,.69,-575,91)
 a=color_shader(t,'Glass',(.984,.994,1),-21,23)
 a.inputs['Roughness'].default_value=.044;a.inputs['IOR'].default_value=1.333
 connect(t,a,'Normal',nm)
 c=color_shader(t,'Transparent',(.99,.998,.997),-29,266)
 finish(t,mix(t,.586,c,a))
 b=B('Running sheets • brass chutes',SEA,True)
 for x,y,h,ang,l in SLIDES:
  with b.at((x,y,0),ang):
   u=np.linspace(0,1,78)
   pts=[];uv=[]
   for v in u:
    xx,z=bed(h,l,v)
    pts.append([(xx,s*.362,z+.018+.003*sin(17*xx+12*s)) for s in steps(-1,1,9)])
    uv.append([(xx,s*.362) for s in steps(-1,1,9)])
   for dx in steps(.017,1.764,24):
    pts.append([(l+dx,s*(.362+.04*dx),.165-.147*dx**2+.003*sin(17*dx+11*s)) for s in steps(-1,1,9)])
    uv.append([(dx+l,s*.362) for s in steps(-1,1,9)])
   b.grid(pts,m,uv=uv,flip=True)
 b.finish()
def seawater():
 poolshell()
 if "pour" in sys.argv:
  from rivulets import pour
  pour()
 else:slide_water()
 a=sys.argv
 spacing=float(a[a.index('pitch')+1]) if 'pitch' in a else .088
 strength=float(a[a.index('waves')+1]) if 'waves' in a else 1.
 surface=waterfield(spacing,strength)
 from splash import apply
 apply(surface)
 if "lightwater" in sys.argv:
  from underlight import shiver
  shiver()
