import sys,os
sys.dont_write_bytecode=True
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),'poplar')]
from probe import *
import perch as m
from mathutils import Vector
arg=sys.argv[sys.argv.index('--')+1:]
sc=subset(others=('Pacific • afternoon',))
sun=sc.objects['Pacific • afternoon']
print('Sun',sun.data.type, sun.data.energy, sun.data.angle)
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=12
sc.cycles.use_denoising=True
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.preview_samples=1
sc.cycles.max_bounces=4
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=2
sc.cycles.transmission_bounces=2
sc.cycles.transparent_max_bounces=6
sc.cycles.sample_clamp_indirect=4.
sc.render.threads_mode='FIXED';sc.render.threads=3
sc.render.use_persistent_data=True
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='8'
sc.render.film_transparent=False
sc.world=bpy.data.worlds.new('Skylight')
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.38,.54,.64,1.)
bg.inputs[1].default_value=.69
sc.view_settings.view_transform='AgX'
cam_data=bpy.data.cameras.new('Inspector')
cam=bpy.data.objects.new('Eyepoint',cam_data)
sc.collection.objects.link(cam)
sc.camera=cam
cam_data.sensor_fit='HORIZONTAL'
cam_data.sensor_width=36
track=np.load('geometry/sub8.npy')
def shot(what,fr,prefix):
 sc.frame_set(fr)
 width,height=344,498
 aim=(19.13,56.07,1.89)
 near=track[fr-1,:3]
 field=.969
 if what=='head':
  aim=(19.1,56.07,2.349);field=.407
  width,height=320,368
 elif what=='sitter':pass
 elif what=='dress':
  aim=(22.412,62.928,2.565);field=.634
  width,height=410,380
 elif what=='strap':
  aim=(19.107,56.02,2.066);field=.571
  width,height=410,368
 elif what=='guard':
  aim=(22.4,62.918,2.38);field=1.10
 elif what=='side':
  aim=(19.124,55.89,1.621);near=(18.4,53.18,2.33);field=.476
  width,height=390,346
 elif what=='hand':
  aim=(19.131,55.79,1.587);near=(17.82,54.47,2.39);field=.279
  width,height=370,356
 elif what=='back':
  aim=(22.43,62.918,2.24);near=(25.,62.09,2.5);field=.82
  width,height=390,430
 elif what=='ring':
  aim=(22.4,62.93,2.80);field=.51
  width,height=348,405
 else:raise ValueError(what)
 direction=Vector(aim)-Vector(near)
 cam.location=near
 cam.rotation_mode='QUATERNION'
 cam.rotation_quaternion=direction.to_track_quat('-Z','Y')
 cam_data.lens=36.*direction.length/field
 sc.render.resolution_x=width
 sc.render.resolution_y=height
 sc.render.filepath=str((ROOT/'pummel')/f'{prefix}-{what}-{fr}.png')
 stamp(f'Shot {prefix}-{what}-{fr}')
 bpy.ops.render.render(write_still=True)
def takes(prefix):
 for a in arg:
  if ':' not in a:continue
  what,frames=a.split(':')
  for frame in frames.split(','):shot(what,int(frame),prefix)
if 'both' in arg:takes('old')
print(m.apply(sc),flush=True)
from pummel.weave import sew
for k,name in names.items():
 print('Smoothing',k,sew(sc.objects[name],[(1,17.4),(517,17.4),(546,1.75),(620,1.75),(651,17.4)]))
takes('smooth')
stamp('Rendered')
