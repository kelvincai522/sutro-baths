"""Cycles point rendering for the wind-blown component of the breaking waves."""
from outcrop import *
from boil import S0
DRIFT='Volume radius'
def foam():
 m,t=mat('Sea spray • foam fragments and mist','#c6d9df')
 signed=node(t,'ShaderNodeAttribute',-2089,483,attribute_name=DRIFT).outputs['Fac']
 fine=calc(t,'LESS_THAN',signed,0.,x=-1787,y=463)
 strength=blend(t,.716,.078,fine,-1502,627)
 g=node(t,'ShaderNodeNewGeometry',-2131,-14)
 cosi=vec(t,'DOT_PRODUCT',g.outputs['Incoming'],g.outputs['Normal'],-1749,-76)
 side=smooth(t,cosi,.013,.987,.012,1.,-1419,-72)
 opacity=calc(t,'MULTIPLY',strength,side,x=-1127,y=529)
 cloud=color_shader(t,'Diffuse',(.613,.692,.728),-587,-243)
 connect(t,cloud,'Roughness',.891)
 thin=luminous(t,(.319,.416,.491),-524,-439)
 light=node(t,'ShaderNodeAddShader',-293,-271)
 connect(t,light,0,cloud);connect(t,light,1,thin)
 clear=color_shader(t,'Transparent',(1.,1.,1.),-394,3)
 q=mix(t,opacity,clear,light,-71,112)
 finish(t,q,x=221,y=156)
 try:m.cycles.emission_sampling='NONE'
 except:pass
 return m
def data(f):return np.load(S0/'spray'/('spindrift%+04d.npy'%f))
def model(mist=.525,drops=.795):
 mat=foam()
 cloud=data(1)
 mesh=bpy.data.meshes.new('The breaker • spray sites')
 mesh.vertices.add(len(cloud))
 mesh.vertices.foreach_set('co',np.ascontiguousarray(cloud[:,:3]).ravel())
 attr(mesh,DRIFT,'FLOAT',cloud[:,3])
 mesh.materials.append(mat)
 mesh.update()
 o=obj('Spindrift • white water overtopping the sill',mesh,SEA)
 o.visible_shadow=False;o.visible_diffuse=False
 o.visible_transmission=False;o.visible_volume_scatter=False
 o.visible_glossy=False
 tree=bpy.data.node_groups.new('Sea spray • radii and dispersion','GeometryNodeTree')
 tree.interface.new_socket(name='Sites',in_out='INPUT',socket_type='NodeSocketGeometry')
 tree.interface.new_socket(name='White water',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 inp=node(tree,'NodeGroupInput',-1548,833)
 out=node(tree,'NodeGroupOutput',237,754)
 r=node(tree,'GeometryNodeInputNamedAttribute',-1752,0,data_type='FLOAT')
 connect(tree,r,'Name',DRIFT)
 z=r.outputs['Attribute']
 a=calc(tree,'MULTIPLY',z,-mist,x=-1354,y=231)
 b=calc(tree,'MULTIPLY',z,drops,x=-1354,y=-82)
 c=calc(tree,'MAXIMUM',a,b,x=-1066,y=168)
 pts=node(tree,'GeometryNodeMeshToPoints',-695,684,mode='VERTICES')
 connect(tree,pts,'Mesh',inp)
 connect(tree,pts,'Radius',c)
 final=node(tree,'GeometryNodeSetMaterial',-324,716)
 connect(tree,final,0,pts);connect(tree,final,'Material',mat)
 connect(tree,out,0,final)
 mod=o.modifiers.new('Spray and foam','NODES')
 mod.node_group=tree
 assert all(k.is_valid for k in tree.links)
 scene.cycles.transparent_max_bounces=28
 o['Per-particle data']='A signed radius distinguishes aerated foam from suspended mist.'
 return o
def update(o,f):
 p=data(f)
 o.data.vertices.foreach_set('co',np.ascontiguousarray(p[:,:3]).ravel())
 o.data.attributes[DRIFT].data.foreach_set('value',np.ascontiguousarray(p[:,3]))
 o.data.update()
