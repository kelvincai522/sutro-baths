"""Prepare UV-preserving mesh levels for the revetment and the seaward faces.

CC0 photogrammetry by the Poly Haven artists. Simplification retains the UV
seams. Use the surveyed cliff shape for the silhouette and isolated fragments
to return texture and overhangs to the broadest measured faces.
"""
from headland import *
from scans import out as scans
import json,ctypes as ct
from scipy.spatial.transform import Rotation
folder=M/'scans';folder.mkdir(exist_ok=True)
lib=ct.CDLL(str(Path(__file__).parent/'geomopt.so'))
ptr=ct.c_void_p;sz=ct.c_size_t;flt=ct.c_float
opt=lib.meshopt_simplifyWithAttributes
opt.restype=sz
opt.argtypes=[ptr,ptr,sz,ptr,sz,sz,ptr,sz,ptr,sz,ptr,sz,flt,ct.c_uint,ptr]
def read(name):
 p=scans/name
 d=json.loads(next(p.glob('*.gltf')).read_text())
 buf=[(p/Path(k['uri']).name).read_bytes() for k in d['buffers']]
 def getter(a):
  acc=d['accessors'][a]
  view=d['bufferViews'][acc['bufferView']]
  width={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[acc['type']]
  tp=np.dtype({5126:'f',5125:'u4',5123:'u2',5121:'u1'}[acc['componentType']])
  stride=view.get('byteStride',tp.itemsize*width)
  start=view.get('byteOffset',0)+acc.get('byteOffset',0)
  v=np.ndarray((acc['count'],width),tp,buf[view['buffer']],start,strides=(stride,tp.itemsize))
  return v.copy()
 for i,mesh in enumerate(d['meshes']):
  nd=next(n for n in d['nodes'] if n.get('mesh',-1)==i)
  rot=Rotation.from_quat(nd.get('rotation',[0.,0.,0.,1.])).as_matrix().astype('f')
  scale=np.float32(nd.get('scale',[1.]*3))
  assert len(mesh['primitives'])==1
  spec=mesh['primitives'][0]
  get=lambda k:getter(spec['attributes'][k])
  def zup(x):return np.column_stack((x[:,0],-x[:,2],x[:,1]))
  x=zup((get('POSITION')*scale)@rot.T)
  n=norm(zup((get('NORMAL')/scale)@rot.T))
  uv=get('TEXCOORD_0')
  uv[:,1]=1.-uv[:,1]
  f=getter(spec['indices']).reshape(-1,3).astype('u4')
  yield x,n,uv,f
def simplify(x,n,uv,f,level):
 if len(f)<level:return x,n,uv,f
 a=np.ascontiguousarray(np.column_stack((uv,n)),dtype='f')
 weights=np.array([.124,.124,.054,.054,.054],'f')
 final=np.empty_like(f)
 err=flt(0.)
 count=opt(final.ctypes.data,f.ctypes.data,f.size,x.ctypes.data,len(x),12,a.ctypes.data,20,weights.ctypes.data,5,None,level*3,.565,0,ct.byref(err))
 assert count%3==0 and count<=f.size and count>=18
 final=final[:count//3]
 used=np.zeros(len(x),'?')
 used[final.ravel()]=True
 index=np.cumsum(used,dtype='i')-1
 return x[used],n[used],uv[used],index[final]
def make():
 data={}
 for folder0 in sorted(scans.iterdir()):
  if not folder0.is_dir(): continue
  name=folder0.name
  stone=name.startswith(('boulder','rock_','namaqualand'))
  foliage=name.startswith('shrub')
  face=name.startswith('coastal_cliff')
  if stone: levels=[14438,3820,1076]
  elif foliage: levels=[6900]
  else: levels=[181350,59990]
  for i,(v,n,uv,f) in enumerate(read(name)):
   key=name+'_'+str(i)
   assert v.shape==n.shape and len(uv)==len(v)
   bottom=v.min(0);top=v.max(0)
   center=(top+bottom)*.5
   if foliage:center[2]=bottom[2]
   v-=center
   length=top-bottom
   area=np.linalg.norm(np.cross(v[f[:,0]]-v[f[:,1]],v[f[:,0]]-v[f[:,2]]),axis=1)
   vis=np.sum(n[f[:,0]]*area[:,None],axis=0)/area.sum()
   # Select the genuinely fractured pieces instead of rectangular scan feet.
   box=np.ptp(v,0)
   tags=dict(stone=stone,plant=foliage,cliff=face,name=name,span=length.tolist(),normal=vis.tolist(),levels=[])
   for j,level in enumerate(levels):
    dx,dn,du,df=simplify(v,n,uv,f,level)
    sub=key+'_'+str(j)
    np.savez(folder/(sub+'.npz'),v=dx,n=dn,uv=du,f=df.astype('i'))
    tags['levels'].append([sub,len(df)])
   data[key]=tags
   print(key,box.round(2),vis.round(2),[a[1] for a in tags['levels']],flush=True)
 (M/'library.json').write_text(json.dumps(data,indent=1))
if __name__=='__main__':make()
