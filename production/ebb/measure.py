import numpy as np
import sys,os,time
from pathlib import Path
from toboggan import _BONES,_rows
from slowpull import PARENTS
def snapshot(body):
 rig=body.parent
 action=rig.animation_data.action
 return {(c.data_path,c.array_index):_rows(c) for c in action.fcurves}
def poses(body):
 rig=body.parent
 pb=[rig.pose.bones[n] for n in _BONES]
 heads=np.asarray([rig.matrix_world @ b.head for b in pb])
 matrices=np.asarray([(rig.matrix_world @ b.matrix @ b.bone.matrix_local.inverted()).to_3x3() for b in pb])
 return heads,matrices
def compare_keys(old,body,n):
 new=snapshot(body)
 added=set(new)-set(old)
 print('added',n,sorted(added))
 assert len(added)==(0 if n==288 else 8)
 for key in added:
  assert all(new[key][-1,0]<120. for _ in (0,))
 for key,bef in old.items():
  aft=new[key]
  assert np.array_equal(bef[bef[:,0]>=120],aft[aft[:,0]>=120]),key
def sample(body,n,name,f,cache=False):
 folder=TMP/name
 folder.mkdir(exist_ok=True)
 mp=folder/f'{n}-p.npy'
 jf=folder/f'{n}.npz'
 if cache and mp.exists() and jf.exists():
  v=np.load(mp,mmap_mode='r')
  h=np.load(jf)
  if np.array_equal(h['f'],f):
   for t in (1.,31.,65.,117.,162.,471.,1427.):
    i=int(np.searchsorted(f,t));assert f[i]==t
    dg=take(t)
    j,m=poses(body)
    assert np.array_equal(v[i],xyz(body,dg,True)),(t,'verts')
    assert np.array_equal(h['j'][i],j) and np.array_equal(h['m'][i],m)
   stamp('cached',name,n)
   return
 v=np.lib.format.open_memmap(mp,mode='w+',dtype='f',shape=(len(f),len(body.data.vertices),3))
 j=np.empty((len(f),25,3))
 m=np.empty((len(f),25,3,3))
 for i,t in enumerate(f):
  dg=take(float(t))
  j[i],m[i]=poses(body)
  v[i]=xyz(body,dg,True)
  if i%256==0:stamp('capture',name,n,t)
 v.flush()
 assert np.isfinite(v).all() and np.isfinite(j).all() and np.isfinite(m).all()
 sk=bones(body.parent)[3]
 par=PARENTS[1:]
 shift=(m[:,par]@(sk[None,1:,0]-sk[None,par,0])[...,None])[...,0]
 err=np.max(np.abs(j[:,par]+shift-j[:,1:]))
 orth=np.max(np.abs(m.swapaxes(-1,-2)@m-np.eye(3)))
 print('fit',n,name,'ortho',orth,'joint',err)
 assert err<1.e-4 and orth<1.e-4
 np.savez(jf,j=j,m=m,f=f,sk=sk)
 del v
 stamp('saved',n,name)
def run(ctx):
 globals().update(ctx)
 import ebb
 f=np.r_[.25,.5,.75,np.arange(1.,162.01,.25),162.125,162.5,163.25,219.,419.,471.,698.25,1440.-13.,1440.]
 original={k:snapshot(o) for k,o in zip(ACTORS,cast)}
 # Exercise the single-user copy path for all three, also in a small subset.
 held=[o.copy() for o in cast]
 print('mesh data',[(o.data.name,o.data.users) for o in cast])
 for n,o in zip(ACTORS,cast):
  sample(o,n,'original',f,True)
 print('apply',ebb.apply(sc),flush=True)
 stamp('updated')
 for n,o,c in zip(ACTORS,cast,held):
  assert o.data!=c.data and c.data.shape_keys is None
  assert np.array_equal(xyz(o),xyz(c)) and len(o.data.attributes)==len(c.data.attributes)
  compare_keys(original[n],o,n)
  sample(o,n,'revised',f)
  a=np.load(TMP/f'original/{n}-p.npy',mmap_mode='r')
  b=np.load(TMP/f'revised/{n}-p.npy',mmap_mode='r')
  for i in range(3):
   assert np.array_equal(b[i],b[3]),('first pose',n,f[i],np.max(abs(b[i]-b[3])))
  i=int(np.searchsorted(f,119.))
  for k in range(i,len(f)):
   assert np.array_equal(a[k],b[k]),(n,f[k],np.max(abs(a[k]-b[k])))
  print(n,'matching F119+ probes',len(f)-i,len(o.data.vertices))
  mv=[]
  for k in range(4,i):
   mv.append(np.linalg.norm(b[k]-b[k-1],axis=1).max()*96.)
  print(n,'max m/s',max(mv),'F',f[4+np.argmax(mv)])
  del a,b
 stamp('checked first pose, original keys & later surfaces')
