"""Install & validate the pressure sample geometry in the standalone file.
No Python drivers. The two frames of reference are the stationary domain and
the midpoint of each shutter. A packed rate field supplies within-frame motion.
"""
from pathlib import Path
import bpy,numpy as np,sys,json,hashlib
here=Path(__file__).resolve().parent
root=here.parent
if str(root) not in sys.path:sys.path.insert(0,str(root))
from alongbrass import Builder,VELOCITY,OPTICS,MIST,GLASS,ease
import alongbrass,releasewater
from breakwater import BED,VEIL,N_BED,N_VEIL
from studio import animate
RUN=3
OFFSET=608
NAME='Western plunge • water at the heels'
NAME2='Crossing the western walk'
OLD='Brass run • section 3'
RADIUS='Radius of separated drop'
LIVE='Western plunge • visibility'
FLOW='Western plunge • brass'
HEAD='Western plunge • edge'
TOE='Western plunge • heels'
def read(base):
 info=json.loads((base/'layout.json').read_text())
 return info
def packed(base,data):
 images=[]
 for rec in data['files']:
  p=base/rec['file']
  a=bpy.data.images.load(str(p),check_existing=False)
  a.name=p.name
  a.colorspace_settings.name='Non-Color'
  a.alpha_mode='CHANNEL_PACKED';a.use_half_precision=True
  a['Units']='Cartesian coordinates. Metres and metres per frame. Numerical EXR.'
  a.pack()
  path='//Packed/'+rec['file']
  for pf in a.packed_files:pf.filepath=path
  a.filepath_raw=path
  assert a.packed_file.size==rec['size']
  images.append(a)
 return images
class Native(Builder):
 def __init__(self,name):
  self.bpy=bpy
  self.tree=bpy.data.node_groups.new(name,'GeometryNodeTree')
  for i in ('INPUT','OUTPUT'):
   self.tree.interface.new_socket(name='Geometry',in_out=i,socket_type='NodeSocketGeometry')
  self.tree.is_modifier=True
 def on(self,t,a,b,x,y):
  return self.math('COMPARE',x,y,t,.5*(a+b),.5*(b-a),label='During the approach')
 def finish(self,result,x=4274,y=1738):
  self.set(self.node('NodeGroupOutput',x,y),0,result)
  for e in self.tree.links:
   assert e.is_valid,(e.from_node.name,e.to_node.name)
  return self.tree
 def replace(self):
  entry=self.node('NodeGroupInput',-1354,1100).outputs[0]
  f=self.node('GeometryNodeInputSceneTime',-1390,150).outputs['Frame']
  # At the two dissolve margins the material carries the handover. Remove
  # neutral invisible sheets to spare the refractive path during the run.
  vis=self.on(f,OFFSET+666.49,OFFSET+756.52,-1021,147)
  part=self.op('GeometryNodeInputNamedAttribute',-883,614,{'Name':OLD},data_type='FLOAT')
  flag=self.math('GREATER_THAN',-657,610,part,.5)
  m=self.op('GeometryNodeDeleteGeometry',-391,743,{'Geometry':entry,'Selection':flag},
            'One of seven water feeds',mode='ALL',domain='FACE')
  out=self.op('GeometryNodeSwitch',15,954,{'Switch':vis,'True':m,'False':entry},input_type='GEOMETRY')
  return self.finish(out,398,998)
 def build(self,info,images):
  entry=self.node('NodeGroupInput',-1003,1826).outputs[0]
  time=self.node('GeometryNodeInputSceneTime',-5050,1151).outputs['Frame']
  frame=self.math('ROUND',-4831,1157,time,label='Shutter centre')
  delta=self.math('SUBTRACT',-4546,1214,time,frame,label='Time within shutter')
  tile=self.math('SUBTRACT',-4598,852,frame,info['start'])
  gate=self.on(time,OFFSET+655.5,OFFSET+777.5,-4388,-1255)
  nx,ny=info['grid']
  w=info['nx'];h=info['ny']
  idx=self.node('GeometryNodeInputIndex',-4556,432).outputs[0]
  column=self.math('MODULO',-4252,484,idx,w)
  col=self.math('ADD',-4022,532,column,.5)
  row=self.math('DIVIDE',-4231,143,idx,w)
  row=self.math('FLOOR',-4012,139,row)
  row=self.math('ADD',-3800,137,row,.5)
  ix=self.math('MODULO',-3946,1102,tile,nx)
  iy=self.math('DIVIDE',-4013,812,tile,nx)
  iy=self.math('FLOOR',-3788,848,iy)
  u=self.math('MULTIPLY_ADD',-3539,816,ix,w,col)
  v=self.math('MULTIPLY_ADD',-3552,458,iy,h,row)
  u=self.math('DIVIDE',-3316,826,u,w*nx)
  v=self.math('DIVIDE',-3326,462,v,h*ny)
  uv=self.op('ShaderNodeCombineXYZ',-3050,684,{0:u,1:v})
  def load(im,y):
   x=self.node('GeometryNodeImageTexture',-2751,y,'Sample at the texel centre',interpolation='Closest',extension='EXTEND')
   self.set(x,'Image',im);self.set(x,'Vector',uv)
   return x.outputs['Color'],self.math('SUBTRACT',-2427,y-62,x.outputs['Alpha'],.25)
  offset,air=load(images[0],1131)
  rate,weight=load(images[1],467)
  travel=self.vec('SCALE',-2046,1363,rate,delta)
  tx=self.vec('ADD',-1719,1500,offset,travel)
  rad=self.op('GeometryNodeInputNamedAttribute',-1929,300,{'Name':RADIUS},data_type='FLOAT')
  grade=self.op('ShaderNodeCombineXYZ',-1588,880,{0:air,1:weight,2:rad})
  place=self.op('GeometryNodeSetPosition',-699,1824,{'Geometry':entry,'Offset':tx},'Computed position')
  place=self.write(place,OPTICS,grade,-441,1817)
  place=self.write(place,VELOCITY,rate,-147,1811)
  # Remove only inactive droplets. The ribbons retain their topology for
  # every sample within the shutter. Clear gaps are encoded optically.
  separate=self.node('GeometryNodeSeparateGeometry',331,1715,'Free drops',domain='POINT')
  self.set(separate,'Geometry',place)
  seed=self.math('GREATER_THAN',58,1119,rad,.0001)
  self.set(separate,'Selection',seed)
  film=separate.outputs['Inverted']
  src=separate.outputs['Selection']
  tint=self.attribute(OPTICS,72,-10)
  a=self.op('ShaderNodeSeparateXYZ',255,161,{0:tint},out='Y')
  discard=self.math('LESS_THAN',445,329,a,.0014)
  active=self.op('GeometryNodeDeleteGeometry',742,695,{'Geometry':src,'Selection':discard},domain='POINT')
  drops=self.droplets(active,bpy.data.materials[MIST])
  join=self.node('GeometryNodeJoinGeometry',3383,1377,'Film and spray')
  for c in (drops,film):self.set(join,'Geometry',c)
  result=self.op('GeometryNodeSwitch',3776,1670,{'Switch':gate,'True':join.outputs[0]},
           'Crossing the western walk',input_type='GEOMETRY')
  return self.finish(result)
def replace(obj,veil):
 me=obj.data
 k=N_VEIL if veil else N_BED
 assert len(me.vertices)==7*k
 # Per-face mark, retained through the existing spring and rupture modifiers.
 a=me.attributes.new(OLD,'FLOAT','FACE')
 starts=np.empty(len(me.polygons),np.int32);idx=np.empty(len(me.loops),np.int32)
 me.polygons.foreach_get('loop_start',starts);me.loops.foreach_get('vertex_index',idx)
 indices=idx[starts]-k*RUN
 selected=(indices>=0)&(indices<k)
 if not veil:selected&=(indices<2816)|(indices>=2942)
 assert np.mean(selected)>.113
 a.data.foreach_set('value',selected.astype('f'))
 me.update()
 m=obj.modifiers.new(NAME2+' • remove base layer','NODES')
 m.node_group=Native(m.name+(' • end' if veil else ' • bed')).replace()
 return int(np.sum(selected))
def dissolve():
 for name in ('Live water • sheet on the bronze','Live water • broken streamers','Chute • stretched water'):
  mat=bpy.data.materials[name]
  t=mat.node_tree
  output=next(node for node in t.nodes if node.type=='OUTPUT_MATERIAL' and node.is_active_output)
  x=output.location.x-207;y=output.location.y
  prior=output.inputs['Surface'].links[0].from_socket
  g=Builder.__new__(Builder);g.bpy=bpy;g.tree=t
  attr=g.op('ShaderNodeAttribute',x,y+926,{},out='Fac',attribute_name=OLD)
  phase=g.node('ShaderNodeValue',x,y+586,LIVE)
  phase.name=LIVE
  fr=np.arange(654.,780.)
  weight=ease(fr,655.6,666.3)*ease(fr,777.4,756.8)
  animate(t,phase.outputs[0].path_from_id('default_value'),fr+OFFSET,weight)
  amount=g.math('MULTIPLY',x+301,y+623,attr,phase.outputs[0])
  through=g.op('ShaderNodeBsdfTransparent',x+336,y-88,{})
  result=g.op('ShaderNodeMixShader',x+586,y+118,{0:amount,1:prior,2:through})
  g.set(output,'Surface',result)
  output.location=(x+805,y+127)
  assert all(e.is_valid for e in t.links)
def material(name,scale,strength,rough):
 m=bpy.data.materials[GLASS].copy();m.name=name
 t=m.node_tree
 for n in t.nodes:
  if n.type=='TEX_NOISE':n.inputs['Scale'].default_value=scale
  if n.type=='BUMP':
   n.inputs['Strength'].default_value=strength
   n.inputs['Distance'].default_value=.00115 if name==FLOW else .00179
  if n.type=='BSDF_GLASS':n.inputs['Roughness'].default_value=rough
 return m
def install(sc,base):
 info=read(base)
 images=packed(base,info)
 domain=np.load(base/'domain.npz')
 points=domain['pos'];faces=domain['quad']
 me=bpy.data.meshes.new(NAME);obj=bpy.data.objects.new(NAME,me)
 me.from_pydata(points.tolist(),[],faces.tolist(),shade_flat=False)
 me.update()
 for name,scale,strength,rough in [(FLOW,112.118,.214,.047),(HEAD,79.39,.267,.033),(TOE,139.63,.284,.062)]:
  me.materials.append(material(name,scale,strength,rough))
 me.polygons.foreach_set('material_index',domain['slot'])
 a=me.attributes.new(RADIUS,'FLOAT','POINT')
 a.data.foreach_set('value',domain['radius'])
 me.update()
 for col in sc.objects[BED].users_collection:col.objects.link(obj)
 obj.modifiers.new(NAME2,'NODES').node_group=Native(NAME2).build(info,images)
 obj.cycles.use_motion_blur=True
 obj.cycles.use_deform_motion=True
 obj['Sample rate']=f"Gravity and pressure at {24*int((base.parent/'steps.txt').read_text()):,} steps per second. Discharge sampled at 192 Hz."
 obj['Water surface']='Inspect from frame 1264 to 1385. Each point carries its own foam density and optical depth.'
 obj['Storage']='Numerical fields in the two packed Western plunge EXRs. Animate or render directly from Blender.'
 obscured=[replace(sc.objects[q],q==VEIL) for q in (BED,VEIL)]
 dissolve()
 print('Flowing water',len(points),'points',len(faces),'quads','superseded faces',obscured,flush=True)
 return obj
def verify(sc,base):
 info=read(base)
 assert sc.objects[NAME].modifiers[NAME2].node_group
 assert len(sc.objects[NAME].data.vertices)==info['count_points']
 for rec in info['files']:
  a=bpy.data.images[rec['file']]
  assert a.packed_file and a.packed_file.size==rec['size']
  assert hashlib.sha256(a.packed_file.data).hexdigest()==rec['sha256']
  assert a.filepath=='//Packed/'+rec['file'] and a.alpha_mode=='CHANNEL_PACKED'
  assert a.colorspace_settings.name=='Non-Color'
 print('Verified both pressure fields and the shutter. Domain',info['count_points'],'verts.',flush=True)
def confirm(sc,base,fr=716+OFFSET,offset=0.,verbose=False):
 f=fr+offset
 sc.frame_set(int(np.floor(f)),subframe=f-np.floor(f))
 dg=bpy.context.evaluated_depsgraph_get()
 ob=sc.objects[NAME].evaluated_get(dg)
 me=ob.data
 if f<=OFFSET+655.5 or f>=OFFSET+777.5:
  assert not len(me.vertices),(f,len(me.vertices))
  return
 ref=np.load(base/('exposure%04d.npz'%fr))
 data=read(base)
 n=data['first_drop']
 verts=np.empty((len(me.vertices),3),np.float32);me.vertices.foreach_get('co',verts.ravel())
 assert len(verts)>=n
 t=np.empty_like(verts);me.attributes[OPTICS].data.foreach_get('vector',t.ravel())
 truth=ref['v']+offset*ref['vel']
 # Join Geometry may order the points last on some Blender releases.
 errors=[np.linalg.norm(A-truth[:n],axis=1) for A in (verts[:n],verts[-n:])]
 a=np.argmin([e.mean() for e in errors])
 e=errors[a];tint=t[:n] if a==0 else t[-n:]
 bits=np.max(np.abs(tint[:,:2]-np.column_stack((ref['a'][:n],ref['w'][:n]))))
 if verbose:
  print('Test',round(float(f),4),len(verts),'points','max Δ',round(float(e.max()*1000),5),'mm','tint',round(float(bits),6),'slot',a,flush=True)
 assert e.max()<.00015 and bits<.001,(f,e.max(),bits,verts[:2],truth[:2])
 for name in (BED,VEIL):
  me=sc.objects[name].evaluated_get(dg).data
  buf=np.empty(len(me.polygons),'f')
  me.attributes[OLD].data.foreach_get('value',buf)
  if 666.5+OFFSET<f<756.5+OFFSET:assert buf.max()<.1,(name,buf.max(),np.sum(buf>.5))
  else:assert buf.max()>.98
