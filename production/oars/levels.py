from pathlib import Path
import sys
sys.path[:0]=[str(Path.cwd()/'fir'),str(Path.cwd()/'whitecap')]
from env import *
import trail
water=trail.WATER
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
with bpy.data.libraries.load(str(ROOT/'scene'/'TOWER.blend'),link=False) as (a,b):
 b.objects=[water]
o=b.objects[0];sc.collection.objects.link(o)
me=o.data
v=pts(o,False)
nx=int(np.flatnonzero(v[:,1]!=v[0,1])[0]);ny=int(np.flatnonzero(v[::nx,0]!=v[0,0])[0])
x,y=v[:nx,0].astype(float),v[:nx*ny:nx,1].astype(float)
xyz=v[:nx*ny].reshape(ny,nx,3)
log((nx,ny,len(v)),o.matrix_world[:],[m.name for m in o.modifiers],x[1]-x[0],y[1]-y[0])
regions={288:(32.1,39.,12.6,19.5),293:(34.,41.8,14.3,21.),294:(35.3,42.9,13.7,20.5)}
xtra={252:(11.54,15.08,25.,34.26),225:(6.11,9.78,52.78,64.87),242:(15.51,21.711,54.72,61.18),223:(2.47,6.207,46.015,59.93),241:(10.04,13.817,50.776,61.5)}
blocks={}
ids=np.arange(nx*ny).reshape(ny,nx)
for k,(a,b,c,d) in regions.items():
 xx=(x>a)&(x<b);yy=(y>c)&(y<d)
 blocks[k]=[x[xx],y[yy],ids[yy][:,xx],[],[]]
fs=np.arange(1,100)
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
 np.savez('oars/level%d.npz'%k,f=fs,x=x,y=y,z=np.asarray(ht),foam=np.asarray(m))
