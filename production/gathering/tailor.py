from drape import *
def moving_axes(l,x):
 g=np.gradient(x,axis=-3)
 t=(np.roll(x,-1,axis=-2)-np.roll(x,1,axis=-2))*.5
 t=unit(apply_map(l.outmap,t));g=apply_map(l.outmap,g)
 n=unit(np.cross(t,g))
 return t,np.cross(n,t),n
def tailor(l,x,details=.42,blur=.8,pin=(.095,.25)):
 h=l.h
 if blur>0:x=gaussian_filter1d(x,blur,axis=0)
 final=apply_map(l.outmap,x)
 if details>0.:
  t0,y0,n0=moving_axes(l,l.raw[None])
  t,y,n=moving_axes(l,x)
  local=l.residual
  final+=details*(t*dot(local,t0)[...,None]+y*dot(local,y0)[...,None]+n*dot(local,n0)[...,None])
 w=ramp(l.uv[:,1],*pin)
 return h.v+(final-h.v)*w[None,:,None]
def original(l,x,details=.42,blur=.8,pin=(.095,.25)):
 return tailor(l,x,details,blur,pin)
def blend(l,q,times=(145.,151.5,206.5,214.)):
 h=l.h
 strength=fade(time,*times)
 return h.v+strength[:,None,None]*(q-h.v)
def solve(k,name,**kw):
 l,x=grid(k,name)
 q=tailor(l,x,**kw)
 return l,q,blend(l,q)
def score(l,v,step=2,quiet=False):
 from hold import touched
 h=l.h;m=touched(l.k)
 coll=colliders(l.k);watch={key:[] for key in ['self',*coll]}
 frames=np.arange(145.,214.01,.25*step)
 top=[]
 for f in frames:
  i=I(f);g=v[i];cloth=g[h.tri]
  nh=selfhit(g,h.tri)
  if len(nh):watch['self'].append([float(f),len(nh)])
  lo=g.min(0);hi=g.max(0)
  for name,tri in coll.items():
   body=m.v[i,tri]
   use=((body.max(1)>lo)&(body.min(1)<hi)).all(1)
   ix=collision(cloth,body[use])
   if name=='waist':
    kept=l.uv[h.tri[ix[:,0]],1].min(1)>.14
    ix=ix[kept]
   if len(ix):watch[name].append([float(f),len(ix)])
 if not quiet:
  print(l.k,'scores',flush=True)
  for key,hits in watch.items():print(key,cluster(hits,.25*step)[:12],flush=True)
 return watch
def ratios(l,v):
 h=l.h
 active=(time>=151.)&(time<=207.)
 q=v[active]
 a,b=h.edges.T
 ratio=length(q[:,b]-q[:,a])/length(h.q[b]-h.q[a])[None,:]
 print(l.k,'edges',np.round(np.percentile(ratio,[0,.2,1,5,50,95,99,99.8,100]),3))
 j=h.tri[:,0];k=h.tri[:,1];m=h.tri[:,2]
 area=lambda q:length(np.cross(q[...,k,:]-q[...,j,:],q[...,m,:]-q[...,j,:]))
 ratio=area(q)/area(h.q)[None,:]
 print(l.k,'areas',np.round(np.percentile(ratio,[0,.2,1,5,50,95,99,99.8,100]),3))
if __name__=='__main__':
 for k in (497,496):
  l,q,v=solve(k,sys.argv[1])
  ratios(l,v);score(l,v,step=4)
