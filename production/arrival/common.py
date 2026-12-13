"""The original scene is accessed through a two-actor library subset only."""
from pathlib import Path
import sys,bpy,json,math
import numpy as np
sys.dont_write_bytecode=True
out=Path(__file__).resolve().parent
root=out.parent
sys.path[:0]=[str(root),str(out)]
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from perch import _coords,_keys,_norm,_unit,_dot,_mv
ACT=(485,601)
CAST=(485,601,486,487)
RELATED=(*CAST,448)
CAM='Tide • continuous tour'
SUN='Pacific • afternoon'
WORLD='Maritime sky • cool fill'
RAIL='Handrails and access steps'
DECK='Raised walkways • individual wet redwood planks'
data={o['seed']:o for tag in ('sun','planks','action') for o in json.loads((root/'geometry'/'perf'/(tag+'.json')).read_text())['people'] if o['seed'] in RELATED}
names={k:o['name'] for k,o in data.items()}
extras={k:'Sea bathing • '+str(k) for k in CAST if k!=601}
def load(source='original',props=True,others=True,light=True):
 wanted={names[k] for k in (CAST if others else ACT)}
 wanted.update(extras[k] for k in extras if others or k in ACT)
 wanted.add(CAM)
 if others:wanted.add(names[448]+' | performance')
 if props:wanted.update((RAIL,DECK))
 if light:wanted.add(SUN)
 src=root/'scene'/'DELTA.blend' if source=='original' else out/(source+'.blend')
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 with bpy.data.libraries.load(str(src),link=False) as (a,b):
  assert not wanted.difference(a.objects),wanted.difference(a.objects)
  b.objects=sorted(wanted)
  if light:b.worlds=[WORLD]
 for obj in b.objects:
  sc.collection.objects.link(obj)
  if obj.parent and obj.parent.name not in sc.objects:sc.collection.objects.link(obj.parent)
 sc.frame_start=1;sc.frame_end=1440
 sc.render.fps=24
 sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100
 sc.camera=sc.objects[CAM]
 if light:sc.world=b.worlds[0]
 sc.frame_set(162)
 bpy.context.view_layer.update()
 return sc
def save(sc,tag='case'):
 sc.frame_set(1)
 sc.render.use_file_extension=True
 sc.render.engine='CYCLES'
 sc.cycles.device='CPU'
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(tag+'.blend')),compress=False,copy=True)
def frame(sc,f):
 sc.frame_set(int(f),subframe=f-int(f))
 return bpy.context.evaluated_depsgraph_get()
def mesh(sc,k):return sc.objects[names[k]]
def wc(o):
 M=np.array(o.matrix_world)
 return _coords(o)@M[:3,:3].T+M[:3,3]
def topo(o):
 t=np.empty((len(o.data.polygons),3),'i');o.data.polygons.foreach_get('vertices',t.ravel())
 m=np.empty(len(t),'i');o.data.polygons.foreach_get('material_index',m)
 return t,m
def weights(o):
 w=np.zeros((len(o.data.vertices),len(o.vertex_groups)),'f')
 for v in o.data.vertices:
  for g in v.groups:w[v.index,g.group]=g.weight
 return w
def tri(o):
 d=o.data
 d.calc_loop_triangles()
 t=np.empty((len(d.loop_triangles),3),'i')
 d.loop_triangles.foreach_get('vertices',t.ravel())
 return t
def project(sc,v):
 x,y,d=world_to_camera_view(sc,sc.camera,v)
 return np.array([x*3840.,(1.-y)*2160.,d])
def projection(camera,dg):
 return np.array(camera.calc_matrix_camera(dg,x=3840,y=2160)@camera.matrix_world.inverted())
