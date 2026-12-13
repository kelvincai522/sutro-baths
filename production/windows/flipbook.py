"""Read measured water heights and ballistic positions with Geometry Nodes.
Packed, non-colour, lossless OpenEXR field textures. No Python handlers.
"""
from outcrop import *
from boil import S0,KEY
from frothcloud import DRIFT
A=S0/'book'
def pack_def(k,info):
 t=bpy.data.node_groups.new('At 24 fps • '+('the moving sea' if k=='surge' else 'airborne spray'),'GeometryNodeTree')
 t.interface.new_socket(name='Domain',in_out='INPUT',socket_type='NodeSocketGeometry')
 t.interface.new_socket(name='Sampled surface',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 entry=node(t,'NodeGroupInput',-108,1337)
 end=node(t,'NodeGroupOutput',1720,1155)
 nx,ny=info[0]['grid'];w,h=info[0]['shape']
 origin=info[0]['first']
 n=nx*ny
 assert len(info)==2 and info[1]['first']==origin+n
 imgs=[]
 for f in info:
  p=A/f['file']
  assert p.stat().st_size==f['size']
  a=imagefile(p,True)
  a.alpha_mode='CHANNEL_PACKED'
  a.use_half_precision=k=='surge'
  a['Use']='Geometry at 24 Hz • lossless field data. Non-colour, channel packed.'
  imgs.append(a)
 frame=node(t,'GeometryNodeInputSceneTime',-5098,1489).outputs['Frame']
 idx=node(t,'GeometryNodeInputIndex',-5081,-149)
 ahead=calc(t,'SUBTRACT',frame,float(origin),x=-4897,y=1488)
 count=calc(t,'FLOOR',ahead,x=-4706,y=1481)
 offset=calc(t,'FRACT',frame,x=-4706,y=1214)
 col=calc(t,'MODULO',idx,float(w),x=-4880,y=275)
 row=calc(t,'DIVIDE',idx,float(w),x=-4880,y=-55)
 row=calc(t,'FLOOR',row,x=-4683,y=-64)
 row=calc(t,'ADD',row,.5,x=-4431,y=-64)
 col=calc(t,'ADD',col,.5,x=-4431,y=283)
 def sample(frame,y):
  sw=calc(t,'GREATER_THAN',frame,n-.5,x=-4075,y=y+693)
  select=node(t,'GeometryNodeSwitch',-3601,y+676,input_type='IMAGE')
  connect(t,select,'Switch',sw)
  connect(t,select,'False',imgs[0]);connect(t,select,'True',imgs[1])
  tile=calc(t,'MODULO',frame,float(n),x=-3993,y=y+289)
  tx=calc(t,'MODULO',tile,float(nx),x=-3709,y=y+254)
  ty=calc(t,'DIVIDE',tile,float(nx),x=-3709,y=y-83)
  ty=calc(t,'FLOOR',ty,x=-3497,y=y-83)
  u=calc(t,'MULTIPLY_ADD',tx,float(w),col,x=-3176,y=y+251)
  v=calc(t,'MULTIPLY_ADD',ty,float(h),row,x=-3176,y=y-84)
  uu=calc(t,'DIVIDE',u,float(w*nx),x=-2941,y=y+251)
  vv=calc(t,'DIVIDE',v,float(h*ny),x=-2941,y=y-84)
  uv=node(t,'ShaderNodeCombineXYZ',-2702,y+293)
  connect(t,uv,0,uu);connect(t,uv,1,vv)
  fetch=node(t,'GeometryNodeImageTexture',-2463,y+492,interpolation='Closest',extension='EXTEND')
  connect(t,fetch,'Image',select);connect(t,fetch,'Vector',uv)
  fetch.label='Texel centres • 24 Hz'
  return fetch.outputs['Color'],fetch.outputs['Alpha']
 p,q=sample(count,799)
 later=calc(t,'ADD',count,1.,x=-4321,y=-382)
 r,s=sample(later,-416)
 dv=vec(t,'SUBTRACT',r,p,-1942,476)
 v=vec(t,'SCALE',dv,offset,-1706,511)
 b=vec(t,'ADD',p,v,-1432,692)
 da=calc(t,'SUBTRACT',s,q,x=-1881,y=-37)
 alpha=calc(t,'MULTIPLY_ADD',da,offset,q,x=-1533,y=-56)
 move=node(t,'GeometryNodeSetPosition',514,1215)
 connect(t,move,'Geometry',entry)
 if k=='surge':
  split0=node(t,'ShaderNodeSeparateXYZ',-1043,497)
  connect(t,split0,0,b)
  pos=node(t,'GeometryNodeInputPosition',-1014,904)
  xyz=node(t,'ShaderNodeSeparateXYZ',-676,873)
  connect(t,xyz,0,pos)
  place=node(t,'ShaderNodeCombineXYZ',13,905)
  connect(t,place,0,xyz.outputs[0]);connect(t,place,1,xyz.outputs[1]);connect(t,place,2,split0.outputs[0])
  data=node(t,'ShaderNodeCombineXYZ',-171,427)
  connect(t,data,0,split0.outputs[1]);connect(t,data,1,split0.outputs[2]);connect(t,data,2,alpha)
  field=KEY;tp='FLOAT_VECTOR'
 else:
  place=b
  data=calc(t,'SUBTRACT',alpha,.5,x=-375,y=368)
  field=DRIFT;tp='FLOAT'
 connect(t,move,'Position',place)
 prop=node(t,'GeometryNodeStoreNamedAttribute',961,1148,domain='POINT',data_type=tp)
 connect(t,prop,0,move);connect(t,prop,'Name',field);connect(t,prop,'Value',data)
 connect(t,end,0,prop)
 for z in t.links:
  if not z.is_valid:raise ValueError((z.from_node,z.to_node))
 return t
def animated(obj,k,info):
 t=pack_def(k,info)
 m=obj.modifiers.new('Samples • '+k,'NODES');m.node_group=t
 obj.modifiers.move(len(obj.modifiers)-1,0)
 obj['Interpolation']='Linear between independent simulations at 24 samples / second'
 obj.cycles.use_deform_motion=True
 obj.cycles.motion_steps=1
def motion(sea,spray,which='full'):
 info=json.loads((A/f'{which}.json').read_text())
 animated(sea,'surge',info['surge'])
 animated(spray,'spray',info['spray'])
 log('Finite volume sea and spray • time fields installed')
