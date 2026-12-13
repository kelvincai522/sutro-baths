from pathlib import Path
import sys
sys.path[:0]=[str(Path.cwd()/'fir'),str(Path.cwd()/'whitecap')]
from env import *
import trail
water=trail.WATER
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
with bpy.data.libraries.load(str(ROOT/'scene'/'DELTA.blend'),link=False) as (a,b):
 b.objects=[water]
o=b.objects[0];sc.collection.objects.link(o)
me=o.data
v=pts(o,False)
nx=int(np.flatnonzero(v[:,1]!=v[0,1])[0]);ny=int(np.flatnonzero(v[::nx,0]!=v[0,0])[0])
x,y=v[:nx,0].astype(float),v[:nx*ny:nx,1].astype(float)
xyz=v[:nx*ny].reshape(ny,nx,3)
log((nx,ny,len(v)),o.matrix_world[:],[m.name for m in o.modifiers],x[1]-x[0],y[1]-y[0])
regions={252:(10.51,16.24,20.6,31.)}
lane=trail.Swimmer(trail.LANES[0])
sel=lane.region(v)
index=np.zeros(len(v),'i');cache=np.zeros((len(v),3),'f')
me.attributes[trail.INDEX].data.foreach_get('value',index)
me.attributes[trail.BANK].data.foreach_get('vector',cache.ravel())
meta=cache[index[sel]].astype('i')
assert np.array_equal(meta,cache[index[sel]])
assert np.all(np.max(meta[:,1:],axis=1)<320)
spans=(meta[:,2]-meta[:,1]+1)*(index[sel]>0)
log('samples',len(sel),np.sum(spans),len(cache),np.max(cache[:,0]))
np.savez('salute/old.npz',xy=v[sel,:2],sel=sel,index=index[sel],meta=meta,cache=cache)
blocks={}
ids=np.arange(nx*ny).reshape(ny,nx)
for k,(a,b,c,d) in regions.items():
 xx=(x>a)&(x<b);yy=(y>c)&(y<d)
 blocks[k]=[x[xx],y[yy],ids[yy][:,xx],[],[]]
fs=np.arange(119,223)
for f in fs:
 dg=setframe(sc,int(f))
 ob=o.evaluated_get(dg);e=ob.data
 a=pts(ob,False)
 wash=e.attributes['wash']
 aa=np.empty(len(wash.data),'f');wash.data.foreach_get('value',aa)
 for (x,y,i,heights,ad) in blocks.values():
  heights.append(a[i,2].astype('f'));ad.append(aa[i])
 if f%16==0:log(f,len(a),np.round(np.percentile(heights[-1],[0,50,100]),4))
for k,(x,y,i,ht,m) in blocks.items():
 assert np.max(abs(np.array(ht)))<.4
 np.savez('salute/original%d.npz'%k,f=fs,x=x,y=y,z=np.asarray(ht),foam=np.asarray(m))
