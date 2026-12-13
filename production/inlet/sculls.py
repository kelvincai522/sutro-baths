"""Fit the opening sculls, retaining every other recorded sample including the two ladder wakes."""
from hashlib import sha256
import numpy as np
import shallows as s
import landings as metal
MAIN=(288,293,294)
GROUP=(288,292,293,294)
DURATION=133
ZERO=1<<23
NOTE='Opening • water around the sculling hands'
def coverage(a):
 t=a[:, :, 1]>0
 begin=np.maximum(np.argmax(t,axis=0)-1,0)
 end=len(t)-np.argmax(t[::-1],axis=0)
 assert end.max()<len(t)
 return begin,end-begin+1
def surface(me,x,y,pts):
 # Resolve the underlying long swell at each joint before forcing the shorter waves.
 frames=DURATION+6
 a=np.concatenate([pts[k][:frames] for k in MAIN],axis=1)
 nx,ny=len(x),len(y)
 uv=(a[:,:,:2]-[x[0],y[0]])/[(x[-1]-x[0])/(nx-1),(y[-1]-y[0])/(ny-1)]
 ij=np.floor(uv).astype('i')
 u,v=np.moveaxis(uv-ij,-1,0)
 index=ij[:,:,0]+nx*ij[:,:,1]
 assert index.min()>0 and index.max()+1+nx<nx*ny
 wts=(1.-np.maximum(u,v),np.minimum(u,v),np.maximum(u-v,0.),np.maximum(v-u,0.))
 q=np.empty((len(me.vertices),3),'f')
 keys=me.shape_keys
 assert len(keys.key_blocks)==19
 for key in keys.key_blocks[1:]:
  key.data.foreach_get('co',q.ravel())
  fc=keys.animation_data.action.fcurves.find(key.path_from_id('value'))
  z=sum(w*q[index+j,2] for w,j in zip(wts,(0,nx+1,1,nx)))
  a[:,:,2]-=z*np.asarray([fc.evaluate(f) for f in range(1,frames+1)])[:,None]
 for k,p in zip(MAIN,np.split(a,len(MAIN),axis=1)):
  pts[k]=pts[k].copy()
  pts[k][:frames]=p
class Hands(metal._Releases):
 def advance(self,f,p,v,side):
  super().advance(f,p,v,side)
  # A palm turned flat lifts a coherent sheet. Fingers tilted back rake
  # the free surface. The smaller return crest starts at the fingertips.
  for i,d in enumerate((side,-side)):
   finger=p[7+i];wrist=p[14+i]
   vel=v[7+i]
   near=np.exp(-((finger[2]+.019)/.046)**2)
   pace=np.linalg.norm(vel[:2]);dig=np.clip(-vel[2],0,1.25)
   if near>.043 and pace>.13:
    a=.77*finger+.23*wrist
    self.lift(f,1,i,d,a,vel,near*(2.21+2.13*pace+3.06*dig),near*(.53+.46*pace+.79*dig))
class Treading(s.Patch):
 def __init__(self,number,window,poses,x,y):
  super().__init__(number,window,poses,x,y)
  self.stride=1
  self.shear=Hands(number)
  self.effort*=1.195
  self.fizz*=1.29
  self.ripple*=1.184
def pool(x,y,poses,current):
 records=[]
 for group,window in s.WINDOWS:
  for k in group:
   if k in GROUP:
    cl=Treading if current and k in MAIN else s.Patch
    p=cl(k,window,poses,x,y)
    records.extend((k,ix,t*p.stride,val) for ix,t,val in p.run())
 rows=np.unique(np.concatenate([v for _,v,_,_ in records]))
 if current:
  # Reconstruct the unchanged neighbour on the existing half-frame lattice
  # before combining wakes. Only combined sites need full-rate timing.
  neighbor=np.zeros((DURATION,len(rows),3),'f')
  for k,ix,t,z in records:
   if k==292:neighbor[t,np.searchsorted(rows,ix)]=z
  neighbor[1::2]=.5*(neighbor[0:-1:2]+neighbor[2::2])
  h=neighbor[::2,:,0]
  bend=h[:-1]+h[1:]-np.r_[h[:1],h[:-2]]-np.r_[h[2:],h[-1:]]
  neighbor[1::2,:,0]+=.09875*bend*np.minimum(1.,3.42*neighbor[1::2,:,1])
  field=neighbor
 else:field=np.zeros((DURATION,len(rows),3),'f')
 active=np.zeros(len(rows),bool)
 for k,ix,t,z in records:
  if current and k==292:continue
  j=np.searchsorted(rows,ix)
  field[t,j,0]+=z[:,0]
  field[t,j,1]+=(1.-field[t,j,1])*z[:,1]
  field[t,j,2]+=z[:,2]
  if k in MAIN:active[j]=True
 return rows,field,active
def arrays(lookup,bank,rows):
 addresses=lookup[rows]
 assert (addresses>0).all() and np.unique(addresses).size==len(addresses)
 head=bank[addresses].astype('i')
 start=head[:,1];n=head[:,2]-start+1
 src=np.abs(head[:,0])+start
 assert np.all(n>0) and np.min(src)>0 and np.max(src+n)<=bank.size
 ix=np.repeat(src-np.cumsum(n)+n,n)+np.arange(n.sum(),dtype='i')
 return head,n,bank.ravel()[ix]
def unchanged(lookup,bank,cols,old):
 # The four trees must reproduce every original contact before replacement.
 head,n,data=arrays(lookup,bank,cols)
 assert (head[:,0]>0).all()
 t=np.repeat(head[:,1]-np.cumsum(n)+n,n)+np.arange(n.sum(),dtype='i')
 assert t.max()<=DURATION//2
 target=s.encode(old[t*2,np.repeat(np.arange(len(n)),n)])
 mismatch=np.sum(target!=data)
 assert mismatch==0,(mismatch,np.max(abs(target-data)))
 return len(data)
def rebind(xyz,lookup,bank,before,after,me=None):
 nx=int(np.flatnonzero(xyz[:,1]!=xyz[0,1])[0]);ny=int(np.flatnonzero(xyz[::nx,0]!=xyz[0,0])[0])
 x,y=xyz[:nx,0].astype(float),xyz[:nx*ny:nx,1].astype(float)
 cols,old,active=pool(x,y,before,False)
 verified=unchanged(lookup,bank,cols,old)
 if me is not None:surface(me,x,y,after)
 rows,fresh,changes=pool(x,y,after,True)
 assert not np.any((lookup[rows]>0)&~np.isin(rows,cols))
 use=(np.isin(rows,cols[active])|changes)&(fresh[::2,:,1]>0.).any(axis=0)
 # Keep sites touched even when an overlapping old footprint recedes.
 assert np.isin(cols[~active],rows).all()
 rows=rows[use];fresh=fresh[:,use]
 bypass=(lookup>0)
 bypass[cols[active]]=False
 bypass[rows]=False
 preserved=np.flatnonzero(bypass)
 head,n,data=arrays(lookup,bank,preserved)
 start=(np.cumsum(n)-n).astype('i')
 tail=start+n-1
 assert np.all(data[tail]==ZERO)
 # All old records end at rest. Reuse a preceding zero as the guard
 # sample of the next record. No colour, timing or slope information is lost.
 share=(data[start]==ZERO).astype('i');share[0]=0
 drop=np.zeros(len(data),bool);drop[start[share>0]]=True
 pos=start-np.cumsum(share)
 prefix=data[~drop]
 first=3*(1+len(rows)+len(preserved))
 newlook=np.zeros_like(lookup)
 newbank=np.zeros_like(bank)
 newlook[preserved]=1+np.arange(len(preserved))
 headers=head.copy()
 headers[:,0]=(first+pos-head[:,1])*np.sign(head[:,0])
 newbank[newlook[preserved]]=headers
 newbank.ravel()[first:first+len(prefix)]=prefix
 prev,sizes,check=arrays(newlook,newbank,preserved)
 assert np.array_equal(data,check) and np.array_equal(n,sizes)
 assert np.array_equal(head[:,1:],prev[:,1:]) and np.array_equal(np.sign(head[:,0]),np.sign(prev[:,0]))
 first+=len(prefix)
 half=fresh[::2]
 mid=.5*(half[:-1]+half[1:])
 h=half[:,:,0]
 bend=h[:-1]+h[1:]-np.r_[h[:1],h[:-2]]-np.r_[h[2:],h[-1:]]
 mid[:,:,0]+=.09875*bend*np.minimum(1.,3.42*mid[:,:,1])
 err=((mid-fresh[1::2])*[1.,.027,.068])**2
 slow,a=coverage(half)
 full,b=coverage(fresh)
 cap=len(newbank)*3-first-14
 assert cap>=a.sum(),(cap,a.sum())
 cost=b-a
 order=np.argsort(-err.sum(axis=(0,2))/np.maximum(1,cost),kind='stable')
 fast=np.zeros(len(rows),bool)
 fast[order]=a.sum()+cost[order].cumsum()<=cap
 count=np.where(fast,b,a)
 step=np.where(fast,1,2)
 start=np.where(fast,full,slow)
 origin=np.cumsum(count)-count-start
 index=np.repeat(np.arange(len(rows)),count)
 wave=fresh[(np.arange(len(index))-origin[index])*step[index],index]
 vals=s.encode(wave)
 newlook[rows]=1+len(preserved)+np.arange(len(rows))
 saved=np.column_stack(((origin+first)*np.where(fast,-1,1),start,start+count-1))
 newbank[newlook[rows]]=saved
 last=first+len(vals)
 newbank.ravel()[first:last]=vals
 h1,n1,d1=arrays(newlook,newbank,rows)
 assert np.array_equal(d1,vals) and np.array_equal(n1,count)
 assert np.all(d1[np.cumsum(count)-1]==ZERO)
 assert np.all(newbank.ravel()[last:]==0)
 pitch=np.asarray([(x[-1]-x[0])/(len(x)-1),(y[-1]-y[0])/(len(y)-1)])
 dense=np.flatnonzero(xyz[nx*ny:,2]==0.)+nx*ny
 ix,iy=np.floor((xyz[dense,:2]-[x[0],y[0]])/pitch).astype('i').T
 base=ix+iy*nx
 def overlay(field):
  return (field[base]|field[base+1]|field[base+nx]|field[base+nx+1])>0
 prev=overlay(lookup)
 # Negative rows include edges of high density patches under the boards.
 mark=overlay(newlook)
 changed=mark!=prev
 newlook[dense]=lookup[dense]
 newlook[dense[changed]]=np.where(mark[changed],-base[changed],0)
 diag=dict(recovered=verified,preserved=len(data),combined=len(rows),samples=len(vals),frame_rate=int(fast.sum()),
           refined_shift=int(changed.sum()),spare=bank.size-last,max_mm=float(1000*abs(wave[:,0]).max()),
           rms_mm=float(1000*np.std(wave[:,0])),foam=float(np.mean(wave[:,2])),excess=int(np.sum(np.abs(wave[:,0])>.0624)))
 return newlook,newbank,diag
def read(sc):
 me=sc.objects[s.WATER].data
 l=np.empty(len(me.vertices),'i')
 b=np.empty((len(l),3),'f')
 me.attributes[s.LOOKUP].data.foreach_get('value',l)
 me.attributes[s.BANK].data.foreach_get('vector',b.ravel())
 return me,l,b
def signature(l,b):
 h=sha256(l.data);h.update(b.data);return h.hexdigest()
def apply(sc,before):
 o=sc.objects[s.WATER]
 me,l,b=read(sc)
 assert NOTE not in o
 v=np.empty_like(b)
 me.vertices.foreach_get('co',v.ravel())
 row,bank,stats=rebind(v,l,b,before,s.tracks(sc),me)
 me.attributes[s.LOOKUP].data.foreach_set('value',row)
 me.attributes[s.BANK].data.foreach_set('vector',bank.ravel())
 me.update()
 o[NOTE]=signature(row,bank)
 verify(sc)
 return stats
def verify(sc):
 me,l,b=read(sc)
 assert signature(l,b)==sc.objects[s.WATER][NOTE] and s.TITLE in sc.objects[s.WATER].modifiers
 h=b[l[l>0]]
 assert np.isfinite(b).all() and (h[:,1]<=h[:,2]).all() and (h[:,0]!=0).all()
 return int(np.count_nonzero(l>0))
if __name__=='__main__':
 z=np.load('inlet/quiet.npz')
 take=lambda g:{int(a[1:]):z[a] for a in z.files if a.startswith(g) and a[1:].isdigit()}
 r,b,d=rebind(z['v'],z['lookup'],z['bank'],take('b'),take('a'))
 print(d,flush=True)
