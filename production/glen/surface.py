"""Export a connected survey subset and the actual eroded shapes under the loose scree."""
from pathlib import Path
import sys,bpy,numpy as np
from mathutils import Euler
root=Path.cwd()
sys.path[:0]=[str(root),str(root/'windows')]
import stonewall as wall,shingle
from breccia import _read
s=bpy.context.scene
shingle.apply(s)
me=s.objects[wall.BANK].data
p=_read(me.vertices,'co')
x,y,z=p.T
use=(x>=-80)&(x<56)&(y>61)&(y<193)
tri=_read(me.loops,'vertex_index',1).reshape(-1,3)
sel=use[tri].all(axis=-1)
tri=tri[sel]
v=np.flatnonzero(use)
loc=np.cumsum(use,dtype='i')-1
attribute=_read(me.attributes['Along the tide'].data,'vector')
print('Ground',len(v),p[v].min(0),p[v].max(0),tri.shape,np.quantile(attribute[v],[0,.5,.94,1],axis=0),flush=True)
np.savez('glen/elevation.npz',v=v,x=p[v],q=loc[tri],attr=attribute[v],orig=np.flatnonzero(sel))
for group in ('worn','recessed','laid','set_rocks'):
 pack={}
 lib=sorted(bpy.data.collections['Specimens • '+group].objects,key=lambda o:o.name)
 for j,o in enumerate(lib):
  v=_read(o.data.vertices,'co');o.data.calc_loop_triangles()
  a=np.empty((len(o.data.loop_triangles),3),'i')
  o.data.loop_triangles.foreach_get('vertices',a.ravel())
  pack['v'+str(j)]=v;pack['q'+str(j)]=a;pack['name'+str(j)]=o.name
  if group=='laid':print(o.name,np.ptp(v,axis=0).round(2),v.mean(0).round(2))
 print(group,len(lib),flush=True)
 np.savez('glen/'+group+'.npz',**pack)
