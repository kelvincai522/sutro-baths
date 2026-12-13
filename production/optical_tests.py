import bpy
def optimise(sc,argv):
 c=sc.cycles
 def arg(k,default):
  return argv[argv.index(k)+1] if k in argv else default
 if 'single' in argv:
  count=0
  for m in bpy.data.materials:
   if not m.use_nodes:continue
   if m.name.startswith(('Wool •','Patrons •','Running ','Groom •','Glass •','Sea light','Eyes •','Rented','Rental','Spray')):
    m.cycles.emission_sampling='NONE'
    count+=1
  print('Limited emission sampling in %d materials'%count)
 if 'nogroup' in argv:
  for m in bpy.data.materials:
   if not m.use_nodes:continue
   tree=m.node_tree
   for n in tree.nodes:
    if n.type=='GROUP' and n.node_tree.name.startswith('Sea light'):
     for k in n.outputs[0].links:tree.links.new(n.inputs[0].links[0].from_socket,k.to_socket)
     tree.nodes.remove(n)
 if 'scat' in argv:
  m=bpy.data.materials['Saline • depth absorption and Fresnel']
  t=m.node_tree
  s=next(n for n in t.nodes if n.type=='VOLUME_SCATTER')
  if 'cut' in argv:
   t.nodes.remove(s)
   a=next(n for n in t.nodes if n.type=='VOLUME_ABSORPTION')
   b=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
   t.links.new(a.outputs[0],b.inputs['Volume'])
  else:s.inputs['Density'].default_value=float(arg('scat',.081))
 if 'all' in argv or 'nolights' in argv:
  for m in bpy.data.materials:m.cycles.emission_sampling='NONE'
 if 'notree' in argv:c.use_light_tree=False
 if 'bounce' in argv:c.max_bounces=int(arg('bounce',5))
 if 'seed' in argv:c.seed=int(arg('seed',0))
 if 'budget' in argv:c.time_limit=float(arg('budget',0))
 if 'samp' in argv:c.sampling_pattern=arg('samp','TABULATED_SOBOL')
 if 'fibre' in argv:
  from fibres import apply_fibres
  apply_fibres()
 if 'crop' in argv:
  r=sc.render
  x0,y0,x1,y1=[int(a) for a in arg('crop','0,0,3840,2160').split(',')]
  r.use_border=True;r.use_crop_to_border=True
  r.border_min_x=x0/3840;r.border_max_x=x1/3840;r.border_min_y=1.-y1/2160;r.border_max_y=1.-y0/2160
 if 'path' in argv:
  import numpy as np
  params=np.load('geometry/'+arg('path','sub6')+'.npy')
  from mathutils import Matrix
  from math import radians
  def rot(a,axis):return Matrix.Rotation(radians(float(a)),3,axis)
  rotq=[tuple((rot(-yaw,'Z')@rot(pitch+90,'X')@rot(roll,'Z')).to_quaternion()) for yaw,pitch,roll in params[:,3:6]]
  for i in range(1,len(rotq)):
   if np.dot(rotq[i-1],rotq[i])<0:rotq[i]=tuple(-q for q in rotq[i])
  repl={'rotation_quaternion':np.float32(rotq),'location':params[:,:3],'lens':params[:,6:7],'dof.focus_distance':params[:,7:8]}
  for block in (sc.camera,sc.camera.data):
   for fc in block.animation_data.action.fcurves:
    if fc.data_path not in repl:continue
    values=repl[fc.data_path][:,fc.array_index]
    assert len(values)==len(fc.keyframe_points)
    coords=np.float32(np.c_[np.arange(1,len(values)+1),values])
    fc.keyframe_points.foreach_set('co',coords.ravel())
    fc.update()
  print('Photographing new route',arg('path','sub6'),flush=True)
