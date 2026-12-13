"""The drops following the swan dive are animated by numerical integration in sling.py.
They are retained as point-by-point timed positions with enough overscan for the shutter."""
from finishes import *
from tideworks import switch
from castdetails import ROLES
from bathfinish import droplets
def apply(sc,k=444):
 folder=ROOT/'geometry'/'close'
 pack=np.load(folder/('cast%d.npz'%k));v=pack['vertices'];f=pack['frames'];tri=pack['tri']
 m=droplets(.193)
 m.name='Airborne drop • '+str(k)
 t=m.node_tree;b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
 connect(t,b,'Roughness',.085)
 connect(t,b,'Transmission Weight',.842)
 connect(t,b,'Specular IOR Level',.526)
 # Small bubbles trapped in the film soften the inside of the drop.
 connect(t,b,'Base Color',(.834,.936,.978))
 m.cycles.emission_sampling='NONE'
 role='Swan' if k==444 else 'Approach'
 co=sc.objects[ROLES[role][0]].users_collection[0]
 drop=fastmesh(role+' • water cast off at takeoff',v[0],tri,sms=True,mat=[m],co=co)
 drop.shape_key_add(name='Gather',from_mix=False)
 set0=drop.data.shape_keys
 for i in range(1,len(v)):
  key=drop.shape_key_add(name='Arc %04d'%f[i],from_mix=False)
  key.data.foreach_set('co',v[i].ravel())
  animate(set0,key.path_from_id('value'),[int(f[i]-1),int(f[i]),int(f[i]+1)],[0.,1.,0.] if i!=len(v)-1 else [0.,1.,1.])
 drop.cycles.use_deform_motion=True
 for s in ('shadow','diffuse','volume_scatter'):setattr(drop,'visible_'+s,False)
 drop['Flight']='The drops leave from the fingers, soaked wool, ankles and toes with the velocity of the moving diver. Gravity and air resistance were evaluated at 288 Hz.'
 switch(drop,int(f[0]),int(f[-1]))
 sc.frame_set(1);bpy.context.view_layer.update()
 print(drop.name,'points',len(v[0]),'keys',len(set0.key_blocks),flush=True)
 assert all(drop.name in s.objects for s in bpy.data.scenes)
 return drop
