exec(open("build.py").read().split("build()\nif")[0])
build()
sc=scene;sc.cycles.samples=20;sc.render.resolution_x=960;sc.render.resolution_y=540
camera_at((34.19,58.69,5.7),(35.5,82,6.18),28)
sc.view_settings.exposure=.35
sc.frame_set(604)
for o in sc.objects:
 if o.animation_data:
  an=o.animation_data
  print('ACT',o.name,an.action,an.action_slot, an.action.slots[:],o.rotation_euler[:],[(fc.data_path,fc.array_index,fc.evaluate(600)) for fc in fcurves(o)],flush=True)
sun=bpy.data.objects['Pacific • afternoon'];sun.rotation_euler=V((1,.537,-.71)).to_track_quat('-Z','Y').to_euler()
for i in range(4):
 sc.cycles.samples=30
 for m in bpy.data.materials:
  if m.use_nodes:
   for n in list(m.node_tree.nodes):
    if n.type=='TEX_IMAGE' and n.projection=='BOX':
     n.projection_blend=[.07,0,1,.2][i]
     if i==3:n.projection='FLAT'
 shot(sc,'previews/testproj%d'%i)
