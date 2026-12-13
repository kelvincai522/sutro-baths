from pathlib import Path
import sys,numpy as np,bpy,time
here=Path.cwd();sw=here/'gathering';sys.path[:0]=[str(here),str(sw)]
import footboard as B,perch as P
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=1440;sc.render.fps=24
sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100
pair=[496,497]
camera='Tide • continuous tour';sun='Pacific • afternoon';sky='Maritime sky • cool fill'
bather=lambda k:'Walking to the tanks  ·  '+str(k)
trim=lambda k:'Sea bathing • '+str(k)
names=[bather(k) for k in pair]+[trim(k) for k in pair]+[camera,sun]
with bpy.data.libraries.load(str(here/'scene/DELTA.blend'),link=False) as (a,b):
 b.objects=[n for n in a.objects if n in names]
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
sc.frame_set(170);dg=bpy.context.evaluated_depsgraph_get()
print('SELECT',len(sc.objects),list(sc.objects.keys()),flush=True)
for k in pair:
 for obj in (bather(k),trim(k)):
  o=sc.objects[obj];e=o.evaluated_get(dg)
  print('OBJ',o.name,o.data.users,len(o.data.vertices),len(o.data.polygons),len(e.data.vertices),o.hide_render,o.hide_viewport)
  print('mods',[(m.name,m.type) for m in o.modifiers])
  print('mats',[(i,t.material.name if t.material else None,t.link) for i,t in enumerate(o.material_slots)])
  print('keys',o.data.shape_keys,'anim',o.animation_data)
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
     if fc:print('field',node.label,len(fc.keyframe_points),np.round([fc.evaluate(f) for f in (145,160,172,190,200,214)],4))
  if obj==trim(k):continue
  rig=o.parent
  print('rig',rig.name,len(rig.pose.bones),rig.animation_data.action.name,rig.animation_data.action.users,rig.location[:],rig.scale[:])
  for c in rig.animation_data.action.fcurves:
   if c.array_index>0:continue
   keys=P._keys(c);sel=keys[(keys[:,0]>=144.)&(keys[:,0]<=215.)]
   if not len(sel):continue
   print('channel',c.data_path,len(keys),len(sel),np.round(sel[:2,0],3),np.round(sel[-2:,0],3),c.keyframe_points[0].interpolation)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(sw/'pair.blend'),compress=False)
