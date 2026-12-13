"""New field library of scrub, cliff, dunes, and fractured faces."""
from marble import *
from scans import get
import hashlib
stones=['coastal_cliff_01','coastal_cliff_04','coast_rocks_05','coast_land_rocks_04','namaqualand_cliff_02']
plants=['grass_medium_01','grass_medium_02','wild_rooibos_bush']
def alpha(name,k='Alpha'):
 p=scans/name
 src=json.loads((p/'map.json').read_text())[k]['1k']
 desc=src['png'] if 'png' in src else src['jpg']
 dst=p/desc['url'].split('/')[-1]
 a=dst.read_bytes() if dst.exists() else get(desc['url'])
 assert hashlib.md5(a).hexdigest()==desc['md5']
 dst.write_bytes(a)
def add(start='library-base'):
 data=json.load(open(M/(start+'.json')))
 for name in stones+plants:
  leaf=name in plants
  if leaf:
   alpha(name)
   if name.startswith('grass'):alpha(name,'dry_diff')
  levels=[3500,976] if leaf else [195000,79000]
  for i,(v,n,uv,f) in enumerate(readmulti(name)):
   key=name+'_'+str(i)
   bottom=v.min(0);hi=v.max(0)
   center=.5*(bottom+hi)
   if leaf:center[2]=bottom[2]
   v-=center
   span=hi-bottom
   a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
   area=np.linalg.norm(a,axis=1)
   vis=np.sum(a,axis=0)/area.sum()
   tags=dict(stone=False,plant=leaf,cliff=not leaf,name=name,span=span.tolist(),normal=vis.tolist(),levels=[])
   for j,level in enumerate(levels):
    dx,dn,du,df=simplify(v,n,uv,f,level)
    sub=key+'_'+str(j)
    np.savez(folder/(sub+'.npz'),v=dx,n=dn,uv=du,f=df.astype('i'))
    tags['levels'].append([sub,len(df)])
   data[key]=tags
   print(key,span.round(2),vis.round(3),[a[1] for a in tags['levels']],flush=True)
 (M/'library.json').write_text(json.dumps(data,indent=1))
def readmulti(name):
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
  vv=[];nn=[];uu=[];ff=[];count=0
  for spec in mesh['primitives']:
   get=lambda k:getter(spec['attributes'][k])
   def zup(x):return np.column_stack((x[:,0],-x[:,2],x[:,1]))
   x=zup((get('POSITION')*scale)@rot.T)
   n=norm(zup((get('NORMAL')/scale)@rot.T))
   uv=get('TEXCOORD_0')
   uv[:,1]=1.-uv[:,1]
   f=getter(spec['indices']).reshape(-1,3).astype('u4')
   vv.append(x);nn.append(n);uu.append(uv);ff.append(f+count);count+=len(x)
  yield np.vstack(vv),np.vstack(nn),np.vstack(uu),np.vstack(ff)
if __name__=='__main__':add()
