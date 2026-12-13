from models import *
PERF=ROOT/'geometry'/'perf'
def reduce_keys(fr,a,tol):
 # Decimate constant runs of the quaternion channels.
 mask=np.ones(len(fr),bool)
 if len(fr)>2:
  m=np.any(np.abs(np.diff(a,axis=0))>tol,axis=1)
  mask[1:-1]=m[1:]|m[:-1]
 return mask
def apply_performance(fig,fr,loc,root,local,cycle=False):
 rg=fig.rig
 rg.rotation_mode='QUATERNION'
 def keys(path,a,cycle):
  def put():
   if path.startswith('pose'):
    pb=rg.pose.bones[path.split('"')[1]];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=a[0]
   else:setattr(rg,path,a[0])
  if len(fr)<2 or np.ptp(a,axis=0).max()<.000012:put()
  else:
   m=reduce_keys(fr,a,.000004)
   animate(rg,path,fr[m],a[m],cycle=cycle)
 keys('location',loc,cycle)
 keys('rotation_quaternion',root,cycle)
 # In the anatomical reference frame, rest pose is identity. Conjugate into the edit bone axes.
 R=np.stack(fig.mu)
 rots=local.copy()
 rots[:,:,1:]=np.einsum('njk,jkl->njl',local[:,:,1:],R)
 for i,name in enumerate(fig.bones):
  keys('pose.bones["'+name+'"].rotation_quaternion',rots[:,i],cycle)
def perform(name,drop=True,subset=None):
 meta=json.loads((PERF/(name+'.json')).read_text());d=np.load(PERF/(name+'.npz'))
 figs=[]
 for i,m in enumerate(meta['people']):
  if subset is not None and i not in subset:continue
  fig=actor(m['key'],m.get('seed',100+i),m.get('name',''),guard=m.get('guard',False),official=m.get('official',False))
  apply_performance(fig,*(d[str(i)+'_'+k] for k in ('fr','loc','root','local')),cycle=m.get('cycle',False))
  figs.append(fig)
 if drop:drop_sources()
 return figs
def audience():
 # Keep every seated figure fully articulated while sharing the performance
 # between well-separated seats. Sources live in Blender collection instances.
 log('Placing spectators in two stands')
 figs=perform('tier',False)
 sources=[]
 for i,fig in enumerate(figs):
  co=bpy.data.collections.new('Patron in the stands   %02d'%(i+1))
  sources.append(co)
  for ob in (fig.body,fig.rig):
   groups=list(ob.users_collection)
   co.objects.link(ob)
   for parent in groups:parent.objects.unlink(ob)
 for ii,p in enumerate(json.loads((PERF/'seatplan.json').read_text())):
  name=('East' if not p['side'] else 'South')+' gallery • row '+chr(65+p['row'])
  ob=empty(name+' | %03d'%(ii+1),'13   Seated spectators • '+('south' if p['side'] else 'east'),p['xyz'])
  ob.instance_type='COLLECTION';ob.instance_collection=sources[p['index']]
  ob.rotation_euler[2]=rad(p['a']);ob.scale=(p['s'],)*3
  ob.empty_display_size=.047
