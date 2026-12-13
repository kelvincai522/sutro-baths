"""Projected water highlights, and slow air bubbles which rise out of the swimmer's wake."""
from finishes import *
from surface import prop_time,SEA
from splash import start_nodes,output,mod,new_mesh,point_attr,named
@lru_cache(None)
def prism():
 t=bpy.data.node_groups.new('Sea light • moving caustics on submerged bodies','ShaderNodeTree')
 t.interface.new_socket(name='Colour',in_out='INPUT',socket_type='NodeSocketColor')
 t.interface.new_socket(name='Light',in_out='OUTPUT',socket_type='NodeSocketColor')
 t.interface.new_socket(name='Glints',in_out='OUTPUT',socket_type='NodeSocketColor')
 input=node(t,'NodeGroupInput',-1228,879)
 out=node(t,'NodeGroupOutput',923,662)
 p=node(t,'ShaderNodeNewGeometry',-1999,517).outputs['Position']
 sep=node(t,'ShaderNodeSeparateXYZ',-1787,879);connect(t,sep,0,p);z=sep.outputs['Z']
 target=vec(t,'SCALE',(.804,.422,-1.),z,-1604,881)
 ground=vec(t,'ADD',p,target,-1390,582)
 anim=noise(t,p,2.31,3.314,.562,-1563,169,w=.0)
 prop_time(anim.inputs['W'],0.41,41.37)
 offset=vec(t,'SCALE',anim.outputs['Color'],.0915,-1246,151)
 uv=vec(t,'SCALE',ground,.249,-1012,545)
 a=tex(t,ART/'focus0.png',vec(t,'ADD',uv,offset,-699,357),data=True,x=-428,y=444)
 b=tex(t,ART/'focus1.png',vec(t,'SUBTRACT',uv,offset,-706,-71),data=True,x=-422,y=-34)
 depth=calc(t,'MULTIPLY_ADD',z,-6.671,.0642,x=-1322,y=1182)
 mask=calc(t,'MAXIMUM',0.,calc(t,'MINIMUM',1.,depth,x=-1037,y=1189),x=-679,y=1164)
 show=calc(t,'MULTIPLY_ADD',a,1.619,b,x=-88,y=188)
 q=calc(t,'MULTIPLY_ADD',show,2.46,.782,x=127,y=181)
 color=rgb(t,'MULTIPLY',input.outputs[0],q,mask,361,602)
 glint=rgb(t,'MULTIPLY',input.outputs[0],(.113,.25,.29),1,138,869)
 water=rgb(t,'ADD',glint,(.013,.047,.052),1,345,839)
 glow=rgb(t,'MULTIPLY',water,calc(t,'MULTIPLY',q,mask,x=349,y=341),1,597,437)
 connect(t,out,0,color);connect(t,out,1,glow)
 return t
def marine(t,col,b):
 if 'lightwater' not in sys.argv:return
 n=node(t,'ShaderNodeGroup',-122,492,node_tree=prism())
 connect(t,n,0,col)
 connect(t,b,'Base Color',n.outputs[0])
 connect(t,b,'Emission Color',n.outputs[1])
 connect(t,b,'Emission Strength',.774)
def bubble_mat():
 m,t=mat('Underwater • suspended air','#adfaff')
 gl=color_shader(t,'Glass',(.897,.965,1.),-505,-7)
 connect(t,gl,'IOR',.75);connect(t,gl,'Roughness',.067)
 layer=node(t,'ShaderNodeLayerWeight',-845,396)
 k=ramp(t,layer.outputs['Facing'],[(0.,.034),(.48,.083),(.764,.238),(.89,.717),(1.,.884)],-624,396)
 cl=bsdf(t,(.43,.748,.79),.187,coat=.31,emit=(.44,.77,1.),power=.928,x=-188,y=144)
 op=mix(t,k,gl,cl,153,238)
 lp=node(t,'ShaderNodeLightPath',29,941)
 tr=color_shader(t,'Transparent',(.964,.985,.989),134,505)
 finish(t,mix(t,lp.outputs['Is Shadow Ray'],op,tr,433,246))
 m.cycles.emission_sampling='NONE'
 return m
def shiver():
 # The individual radii, buoyancy and wobble vary even within a single group.
 r=np.random.default_rng(571092)
 u=r.uniform
 groups=[]
 cam=np.load('geometry/sub3.npy')[431:543]
 for i in range(437):
  if i==0:
   nn=1894
   pts=u([7.86,38.,-2.095],[16.,52.,.036],(nn,3))
   size=np.exp(u(np.log(.00038),np.log(.0023),nn))
  else:
   if i<98:
    # Trailing the diver and the passing scull
    c=u([10.59,42.36,-.49],[15.06,43.01,.025])
   elif i<143:c=u([9.3,43.72,-.96],[10.155,46.375,-.417])
   elif i<179:c=u([10.03,40.062,-.51],[13.13,41.236,-.116])
   elif i<227:c=u([11.53,46.,-.611],[14.35,48.,-.204])
   else:c=u([6.72,37.615,-1.45],[17.1,51.02,.034])
   nn=int(u(6,26))
   sig=u(.026,.221)
   pts=r.normal(c,[sig,sig,sig*1.34],(nn,3))
   size=np.exp(u(np.log(.00087),np.log(.0081),nn))
  rise=np.clip(.026+size*33.11+u(.0,.087,nn),.058,.312)
  # Where most entrainment occurs, a bubble's source is near the underside of a breaking wave.
  vel=np.column_stack((u(-.119,.087,nn),u(-.063,.102,nn),rise))
  x=pts[:,0]
  delta=pts[:,None,:]+vel[:,None,:]*((np.arange(431,543)-481.)/24.)[None,:,None]-cam[None,:,:3]
  dst=np.min(np.linalg.norm(delta,axis=2),axis=1)
  size*=np.clip((dst-.18)/.613,0.,1.)**.89
  groups.append(np.c_[pts,vel,size])
 data=np.vstack(groups);data=data[data[:,-1]>.00032]
 points=data[:,:3]
 mat=bubble_mat()
 o=new_mesh('In suspension • microbubbles and shearing trails',points,[],mat,SEA)
 point_attr(o,'Gas',data[:,6])
 o.shape_key_add(name='Equilibrium')
 ks=o.data.shape_keys
 k=o.shape_key_add(name='Buoyancy',from_mix=False)
 k.slider_min=-1;k.data.foreach_set('co',np.float32(points+data[:,3:6]*4.121).ravel())
 animate(ks,'key_blocks["Buoyancy"].value',[1+24*(20-4.121),1+24*(20+4.121)],[-1.,1.])
 for j in range(2):
  phase='Perturbation '+str(j+1)
  k=o.shape_key_add(name=phase,from_mix=False);k.slider_min=-1
  p=points+r.normal(0,[.0092,.0077,.0035],points.shape)
  k.data.foreach_set('co',np.float32(p).ravel())
  frame=np.arange(410,573,2)
  animate(ks,'key_blocks["'+phase+'"].value',frame,np.sin(frame*(.427+.152*j)))
 # Fade in the air veil as the camera touches the surface.
 for name in ['hide_viewport','hide_render']:animate(o,name,[1,414,567],[1,0,1],mode='CONSTANT')
 t,g=start_nodes('Bubbles • dissolve at the free surface')
 gp=node(t,'GeometryNodeInputPosition',-1663,203)
 ax=node(t,'ShaderNodeSeparateXYZ',-1440,204);connect(t,ax,0,gp)
 z=calc(t,'MULTIPLY_ADD',ax.outputs[2],-9.65,-.21,x=-1258,y=73)
 under=calc(t,'MINIMUM',1.,calc(t,'MAXIMUM',0.,z,x=-1034,y=287),x=-803,y=389)
 fr=node(t,'GeometryNodeInputSceneTime',-1604,-317).outputs['Frame']
 gate0=calc(t,'MULTIPLY_ADD',fr,.0476,-19.945,x=-1377,y=-222)
 gate1=calc(t,'MULTIPLY_ADD',fr,-.0387,21.737,x=-1377,y=-454)
 mix0=calc(t,'MINIMUM',1.,calc(t,'MINIMUM',gate0,gate1,x=-1131,y=-273),x=-931,y=-193)
 wet=calc(t,'MULTIPLY',under,mix0,x=-572,y=274)
 radius=calc(t,'MULTIPLY',wet,named(t,'Gas',-603,-183),x=-346,y=131)
 pe=node(t,'GeometryNodeMeshToPoints',-50,589)
 connect(t,pe,'Mesh',g);connect(t,pe,'Radius',radius)
 st=node(t,'GeometryNodeSetMaterial',246,579)
 connect(t,st,'Geometry',pe);connect(t,st,'Material',mat)
 output(t,st,563,574);mod(o,t)
