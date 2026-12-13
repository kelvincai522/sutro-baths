from pathlib import Path
import sys,numpy as np,bpy,time
here=Path.cwd();sw=here/'balancing';sys.path[:0]=[str(here),str(sw)]
import footboard as B,perch as P
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.frame_start=1;sc.frame_end=1440;sc.render.fps=24
sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100
pair=[626,627]
camera='Tide • continuous tour';sun='Pacific • afternoon';sky='Maritime sky • cool fill'
names=[B.FIGURE[k] for k in pair]+['Sea bathing • '+str(k) for k in pair]+[camera,sun]
props=[]
if (sw/'props.txt').exists():props=(sw/'props.txt').read_text().splitlines()
with bpy.data.libraries.load(str(here/'scene/DELTA.blend'),link=False) as (a,b):
 (sw/'index.txt').write_text('\n'.join(sorted(a.objects)))
 b.objects=[n for n in a.objects if n in names+props]
 b.worlds=[sky]
for o in b.objects:
 if not o:continue
 if o.name not in sc.objects:sc.collection.objects.link(o)
 if o.parent and o.parent.name not in sc.objects:sc.collection.objects.link(o.parent)
for image in bpy.data.images:
 if image.packed_file:
  image.filepath_raw='//Packed/'+Path(image.filepath).name
  for item in image.packed_files:item.filepath=image.filepath
sc.camera=sc.objects[camera];sc.world=b.worlds[0]
sc.frame_set(1040);dg=bpy.context.evaluated_depsgraph_get()
print('SELECT',len(sc.objects),list(sc.objects.keys()),flush=True)
for k in pair:
 for o in B._objects(sc,k):
  print('OBJ',o.name,o.data.users,len(o.data.vertices),len(o.data.polygons),len(o.evaluated_get(dg).data.vertices))
  print('mods',[(m.name,m.type) for m in o.modifiers])
  print('mats',[(i,t.name) for i,t in enumerate(o.data.materials)])
  print('keys',o.data.shape_keys)
  print('anim',o.animation_data)
  print('attrs',[(a.name,a.domain,a.data_type) for a in o.data.attributes if not a.name.startswith('.')])
  print('groups',[(g.index,g.name) for g in o.vertex_groups])
  for mod in o.modifiers:
   if mod.type!='NODES':continue
   tree=mod.node_group
   print('tree',tree.name,len(tree.nodes),tree.users)
   if tree.animation_data and tree.animation_data.action:
    for node in tree.nodes:
     if node.type!='VALUE':continue
     fc=tree.animation_data.action.fcurves.find(node.outputs[0].path_from_id('default_value'))
     if fc:print('field',node.label,len(fc.keyframe_points),np.round([fc.evaluate(f) for f in (1000,1015,1022,1030,1040,1049)],4))
  rig=o.parent
  print('rig',rig.name,len(rig.pose.bones),rig.animation_data.action.name,rig.animation_data.action.users)
  for c in rig.animation_data.action.fcurves:
   if c.array_index>0:continue
   keys=P._keys(c);sel=keys[(keys[:,0]>=996.)&(keys[:,0]<=1052.)]
   if not len(sel):continue
   print('channel',c.data_path,len(keys),len(sel),np.round(sel[:2,0],3),np.round(sel[-2:,0],3),c.keyframe_points[0].interpolation)
for n in props:
 obj=sc.objects.get(n)
 if obj is None:continue
 print('PROP',n,obj.type,obj.data.users,len(obj.data.vertices),len(obj.data.polygons))
 print('pmats',[(i,x.name) for i,x in enumerate(obj.data.materials)])
 print('pmods',[(m.name,m.type) for m in obj.modifiers])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(sw/'pair.blend'),compress=False)
