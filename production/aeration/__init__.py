"""Native subframe display of the buoyant wake at the first stroke.

The field is evaluated on the moving camera clock. Positions and rates
share stable point indices throughout one shutter. Two packed numerical
maps make the result portable without any scripts or external caches.
"""
from pathlib import Path
import bpy,sys,hashlib,json
from hydraulics.native import Native,packed
folder=Path(__file__).resolve().parent
AER='In suspension • microbubbles and shearing trails'
TRACK='Catch and recovery • the first stroke'
MAT='Underwater • air at the moving skin'
PHASE='Individually moving surface pockets'
LEVEL='Incident light • broken surface'
INDEX='Buoyancy • position on the surface'
def foam(src):
 # Use the original immersed glass interface. Change the amount of light
 # received from the room between bubbles, including very small glints.
 assert MAT not in bpy.data.materials
 m=src.copy();m.name=MAT
 t=m.node_tree
 nodes=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED']
 assert nodes
 for i,n in enumerate(nodes):
  sal=n.inputs['Emission Strength']
  if sal.is_linked or sal.default_value<.01:continue
  attr=t.nodes.new('ShaderNodeAttribute')
  attr.location=(n.location.x-1174,n.location.y-506)
  attr.attribute_name=LEVEL
  attr.label='Brightness at this point in the surface film'
  assert abs(sal.default_value-.928)<.001
  t.links.new(attr.outputs['Fac'],sal)
 assert all(k.is_valid for k in t.links)
 m.cycles.emission_sampling='NONE'
 return m
class Spray(Native):
 def build(self,info,images,material):
  time=self.node('GeometryNodeInputSceneTime',-4700,1290).outputs['Frame']
  centre=self.math('ROUND',-4412,1310,time,label='Exposure number')
  dt=self.math('SUBTRACT',-4121,1395,time,centre,label='Offset within shutter')
  part=self.math('SUBTRACT',-4125,989,centre,info['start'])
  idx=self.node('GeometryNodeInputIndex',-4413,432).outputs[0]
  width=info['width']
  col=self.math('MODULO',-4110,556,idx,width)
  u=self.math('MULTIPLY_ADD',-3815,571,col,1./width,.5/width)
  row=self.math('DIVIDE',-4120,321,idx,width)
  row=self.math('FLOOR',-3790,274,row)
  row=self.math('ADD',-3477,251,row,.5)
  y=self.math('MULTIPLY_ADD',-3173,566,part,info['rows'],row)
  v=self.math('DIVIDE',-2871,526,y,info['height'])
  uv=self.op('ShaderNodeCombineXYZ',-2545,794,{0:u,1:v},'Centre of this bubble’s texel')
  def fetch(k,cy):
   tex=self.node('GeometryNodeImageTexture',-2200,cy,('Position and radius','Velocity and phase')[k],interpolation='Closest',extension='EXTEND')
   self.set(tex,'Image',images[k]);self.set(tex,'Vector',uv)
   return tex.outputs['Color'],self.math('SUBTRACT',-1860,cy-15,tex.outputs['Alpha'],.25)
  origin,diam=fetch(0,882)
  velocity,phase=fetch(1,341)
  p=self.vec('ADD',-1575,1167,origin,tuple(info['origin']))
  move=self.vec('SCALE',-1483,1422,velocity,dt)
  pos=self.vec('ADD',-1134,1338,p,move)
  r=self.math('DIVIDE',-1569,878,diam,128.,label='Radius in metres')
  line=self.op('GeometryNodeMeshLine',-1825,1794,{'Count':info['maximum']},'Maximum concurrent population')
  # Store on the points before the selection changes their order.
  h=self.op('GeometryNodeStoreNamedAttribute',-1171,1760,
    {'Geometry':line,'Name':PHASE,'Value':phase},'Phase',data_type='FLOAT',domain='POINT')
  # The light falls smoothly as each air pocket turns. Start and end
  # with the same emission as the adjacent geometry in the hall.
  smooth=self.math('MULTIPLY',-2416,-179,phase,6.2831853)
  pulse=self.math('SINE',-2177,-311,smooth)
  atten=self.math('MULTIPLY_ADD',-1950,-457,pulse,.251,-.347)
  stage=self.math('MINIMUM',-1461,-811,
   self.math('MULTIPLY_ADD',-1706,-601,centre,.10,-43.30),
   self.math('MULTIPLY_ADD',-1706,-917,centre,-1./14.,504./14.))
  stage=self.math('MINIMUM',-1198,-860,stage,1.)
  receive=self.math('MULTIPLY_ADD',-1044,-459,atten,stage,.928)
  h=self.op('GeometryNodeStoreNamedAttribute',-1114,2163,
    {'Geometry':h,'Name':LEVEL,'Value':receive},'Incident light',data_type='FLOAT',domain='POINT')
  h=self.op('GeometryNodeStoreNamedAttribute',-893,1760,
    {'Geometry':h,'Name':INDEX,'Value':idx},'Index within shutter',data_type='INT',domain='POINT')
  keep=self.math('GREATER_THAN',-964,942,r,.000085,label='Omit empty slots')
  cloud=self.op('GeometryNodeMeshToPoints',-486,1738,
    {'Mesh':h,'Selection':keep,'Position':pos,'Radius':r},'Every occupied sample')
  radius=self.node('GeometryNodeInputRadius',-394,885).outputs[0]
  phi=self.op('GeometryNodeInputNamedAttribute',-347,346,{'Name':PHASE},data_type='FLOAT')
  threshold=self.math('MULTIPLY_ADD',-151,-634,stage,-.0078,.00916)
  chosen=self.math('GREATER_THAN',-22,955,radius,threshold)
  split=self.node('GeometryNodeSeparateGeometry',372,1771,'Resolvable pockets',domain='POINT')
  self.set(split,'Geometry',cloud);self.set(split,'Selection',chosen)
  thin=self.op('GeometryNodeSetMaterial',1086,2079,
           {'Geometry':split.outputs['Inverted'],'Material':material},'Small tracers')
  angle=self.math('MULTIPLY',101,369,phi,6.28318530718)
  sway=self.math('SINE',398,267,angle)
  turn=self.math('COSINE',383,53,angle)
  # Approximate oblate deformation. Cross-section and long axis preserve volume.
  size=self.math('MULTIPLY_ADD',369,708,radius,96.,-.038)
  shape=self.math('MULTIPLY_ADD',669,378,sway,.072,1.)
  stretch=self.math('SUBTRACT',964,503,shape,size)
  ratio=self.math('MAXIMUM',1250,470,stretch,.585)
  ratio=self.math('MINIMUM',1511,477,ratio,.992)
  scale=self.math('POWER',1809,512,ratio,-1./3.)
  cross=self.math('MULTIPLY',2083,788,radius,scale)
  axis=self.math('MULTIPLY',2298,493,cross,ratio)
  dims=self.op('ShaderNodeCombineXYZ',2531,783,{0:cross,1:cross,2:axis},'Same volume as the sphere')
  ax=self.math('MULTIPLY',1374,53,sway,.393)
  ay=self.math('MULTIPLY',1675,-186,turn,.349)
  rotate=self.op('ShaderNodeCombineXYZ',2182,55,{0:ax,1:ay,2:angle},'Bubble inclination')
  ball=self.op('GeometryNodeMeshIcoSphere',1290,1688,{'Radius':1.,'Subdivisions':2})
  ball=self.op('GeometryNodeSetShadeSmooth',1750,1598,{'Geometry':ball,'Shade Smooth':True},domain='FACE')
  pockets=self.op('GeometryNodeInstanceOnPoints',2809,1518,
    {'Points':split.outputs['Selection'],'Instance':ball,'Scale':dims,'Rotation':rotate},'Larger irregular pockets')
  pockets=self.op('GeometryNodeRealizeInstances',3112,1655,{'Geometry':pockets},'Track each vertex during exposure')
  surface=self.op('GeometryNodeSetMaterial',3442,1746,{'Geometry':pockets,'Material':material})
  mix=self.node('GeometryNodeJoinGeometry',3801,1971,'Air and spray')
  self.set(mix,'Geometry',thin);self.set(mix,'Geometry',surface)
  active=self.math('COMPARE',3372,1015,time,468.5,35.999,label='The first stroke')
  old=self.node('NodeGroupInput',3785,1090).outputs[0]
  out=self.op('GeometryNodeSwitch',4200,1646,{'Switch':active,'True':mix.outputs[0],'False':old},'Pass the other frames through',input_type='GEOMETRY')
  return self.finish(out,4590,1649)
def apply(sc,take='pond'):
 ob=sc.objects[AER]
 if TRACK in ob.modifiers:return verify(sc,take)
 src=folder/take/'packed'
 layout=json.loads((src/'schedule.json').read_text())
 images=packed(src,layout)
 for img in images:
  img.use_half_precision=False
  img['Units']='Shutter centre positions in metres. Motion is in metres per frame. W holds radius or phase.'
 m=foam(ob.data.materials[0])
 nodes=Spray(TRACK)
 tree=nodes.build(layout,images,m)
 mod=ob.modifiers.new(TRACK,'NODES')
 mod.node_group=tree
 ob['Buoyant wake']='Frames 433–504. Smaller pockets remain as points. Larger ones flatten on the rise. The preceding modifier carries the base field during the other shots.'
 return verify(sc,take)
def verify(sc,take='pond'):
 ob=sc.objects[AER]
 src=folder/take/'packed'
 layout=json.loads((src/'schedule.json').read_text())
 assert len(ob.data.vertices)==8529 and ob.modifiers[-1].name==TRACK
 group=ob.modifiers[TRACK].node_group
 assert group.name==TRACK
 assert all(q.is_valid for q in group.links)
 assert MAT in bpy.data.materials and all(q.is_valid for q in bpy.data.materials[MAT].node_tree.links)
 images=[n.inputs['Image'].default_value for n in group.nodes if n.bl_idname=='GeometryNodeImageTexture']
 assert len(images)==2
 for img,meta in zip(images,layout['files']):
  assert img.users>0 and img.filepath=='//Packed/'+meta['file']
  assert img.colorspace_settings.name=='Non-Color' and img.alpha_mode=='CHANNEL_PACKED'
  assert list(img.size)==[layout['width'],layout['height']]
  assert img.packed_file and img.packed_file.size==meta['size']
  assert hashlib.sha256(img.packed_file.data).hexdigest()==meta['sha256']
 return dict(exposures=layout['end']-layout['start']+1,peak=layout['maximum'],maps=len(images),nodes=len(group.nodes))
