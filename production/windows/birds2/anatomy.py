from pathlib import Path
import collections, sys,types,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import westwind as w
class Mock:
 def __init__(self):
  self.verts=[];self.faces=[];self.mi=[]
 def face(self,idx,mat,sm=True):
  self.faces.append(idx);self.mi.append(mat)
 def pts(self,pts):
  start=len(self.verts);self.verts.extend(pts)
  return start
colors=types.SimpleNamespace(**{k:k for k in 'white pale edge slate ash dark soot yellow horn patch orbit eye black foot'.split()})
def wing(i=0,d=1):
 b=Mock()
 sl,tags=w.wing_panel(b,colors,d,'mantle',i)
 v=np.array(b.verts)
 tri=np.array([(r[0],r[j],r[j+1]) for r in b.faces for j in range(1,len(r)-1)],dtype='i')
 return v,tri,tags,b
def norm(v):return np.linalg.norm(v,axis=-1)
def triangles(v,tri):
 V=v[...,tri,:]
 return np.cross(V[...,1,:]-V[...,0,:],V[...,2,:]-V[...,0,:])*.5
def unit(v):return v/np.maximum(norm(v)[...,None],1.e-18)
def evaluate(i=0,sign=1,stride=1,thin=False):
 s=w.track(i)
 v,tri,tags,b=wing(i,sign)
 vals=[];basis=[]
 keepn=[]
 for name,deltas,values in w.wing_shapes(v,tags,s,sign):
  peak=float(np.max(np.abs(values)))
  extent=peak*norm(deltas).max()
  if extent<.000025:continue
  if thin:
   keep=w.reduced(values/peak,.000027/extent)
   values=np.interp(s.f,s.f[keep],values[keep]);keepn.append(len(keep))
  vals.append(values[::stride]);basis.append(deltas.ravel())
 x=(np.array(vals).T@np.array(basis)).reshape((-1,*v.shape))+v[None]
 return types.SimpleNamespace(s=s,f=s.f[::stride],v=v,tri=tri,tags=tags,b=b,x=x,keepn=np.array(keepn))
def check_topology(v,tri,tags):
 count=collections.Counter(tuple(sorted((k,l))) for t in tri for k,l in zip(t,[*t[1:],t[0]]))
 dirs=collections.Counter((k,l) for t in tri for k,l in zip(t,[*t[1:],t[0]]))
 print('vertex',len(v),'tri',len(tri),'incidences',collections.Counter(count.values()),'winding',collections.Counter(dirs.values()),'euler',len(v)-len(count)+len(tri))
 normals=triangles(v,tri)
 print('area=',norm(normals).sum()/2,'volume=',np.sum(np.sum(v[tri[:,0]]*normals,axis=1))/3,'A (mm2)',np.quantile(norm(normals),[0,.001,.01,.05,.5,1.])*1.e6)
 upper=tags[tri][:,:,1].ptp(axis=1)>0.01 if hasattr(v,'ptp') else np.ptp(tags[tri][:,:,1],axis=1)>0.01
 me=(normals[:,2]>0)
 print('main upper',np.sum(me&upper),'lower',np.sum(~me&upper))
 edges={tuple(sorted((k,l))):[] for t in tri for k,l in zip(t,[*t[1:],t[0]])}
 for j,t in enumerate(tri):
  for k,l in zip(t,[*t[1:],t[0]]):
   edges[tuple(sorted((k,l)))].append(j)
 near=np.array([v for v in edges.values() if len(v)==2])
 similarity=np.sum(unit(normals[near[:,0]])*unit(normals[near[:,1]]),axis=1)
 out=np.where((similarity<.4)&np.all(np.ptp(tags[tri[near]][:,:,:,0],axis=2)>.05,axis=1)&(np.prod(normals[near][:,:,2],axis=1)>0))[0]
 print('severe creases',len(out))
 for k in out[:5]:
  print(np.round(similarity[k],3),'%s'%tri[near[k]],tags[tri[near[k][0]],:2].round(3))
 return near
def check_strain(c):
 v=c.v;tri=c.tri; x=c.x;tags=c.tags
 near=check_topology(v,tri,tags)
 rest=triangles(v,tri)
 # ignore cap triangles when testing deformation of wing surface proper
 keep=(np.ptp(tags[tri,:][:,:,0],axis=1)>.05)&(norm(rest)>1.e-6)
 edges=np.array(list(set(tuple(sorted((k,l))) for t in tri[keep] for k,l in zip(t,[*t[1:],t[0]]))))
 L=norm(v[edges[:,0]]-v[edges[:,1]])
 edges=edges[L>.003]
 L=L[L>.003]
 print('edge count',len(edges))
 a2max=[]
 for a in range(0,len(x),60):
  a2max.append(norm(x[a:a+60,edges[:,0]]-x[a:a+60,edges[:,1]])/L)
 strain=np.concatenate(a2max)
 print('edge strain',np.quantile(strain,[0,.0001,.001,.01,.05,.5,.95,.99,.999,.9999,1.]))
 for loc in [np.argmin(strain),np.argmax(strain)]:
  f,e=np.unravel_index(loc,strain.shape)
  print('extreme',strain[f,e],c.f[f],tags[edges[e]][:,:2].round(3),v[edges[e]].round(3))
 angles=np.sum(unit(rest[near[:,0]])*unit(rest[near[:,1]]),axis=1)
 patch=near[(angles>.86)&np.all(keep[near],axis=1)]
 crease=[]
 for a in range(0,len(x),40):
  n=unit(triangles(x[a:a+40],tri))
  dot=np.sum(n[:,patch[:,0]]*n[:,patch[:,1]],axis=-1)
  num=np.sum(dot<0)
  if num:
   j,k=np.unravel_index(np.argmin(dot),dot.shape)
   print('foldover',num,dot.min(),c.f[a+j],tags[tri[patch[k,0]]][:,:2].round(3).tolist())
  crease.append(dot)
 print('crease',np.quantile(np.concatenate(crease),[0,.00001,.001,.01,.25,.5]))
def check_kin(c):
 j=np.argmax(abs(c.v[:,0]))
 p=c.x[:,j]
 h=(c.f[1]-c.f[0])/24.
 v=np.gradient(p,h,axis=0)
 acc=np.gradient(v,h,axis=0)
 nose=(c.f>=1)&(c.f<=288)
 print('tip xyz range',p.min(axis=0),p.max(axis=0),'speed and acc',norm(v)[nose].max(),norm(acc)[nose].max(),'peak frames',c.f[nose][np.argmax(norm(v)[nose])],c.f[nose][np.argmax(norm(acc)[nose])])
if __name__=='__main__':
 c=evaluate(0,1,8)
 check_strain(c)
 del c
 for i in range(5):
  c=evaluate(i);check_kin(c);th=evaluate(i,1,1,True)
  print('keys per side',th.keepn.sum(),'error, mm',norm(c.x-th.x).max()*1.e3)
  del c,th
