"""Compact basis for the changing knuckles. Use sampled offsets in bind space."""
import sys
sys.dont_write_bytecode=True
from fingerfit import hand,poseat,out,_norm,report
from inside import field
import numpy as np
h=hand()
times=np.arange(852.,1093.01,.5)
delta=[];orig=[];target=[]
problems=[]
for f,(p,q,joints) in zip(times,poseat(h,times)):
 delta.append((p-q)@h.U.T)
 orig.append(q)
 target.append(p)
 if 864<=f<=1077:
  hit=field(h,p)
  if hit!='clean':problems.append((f,hit))
print('Exact target overlaps',problems,flush=True)
D=np.array(delta)
W=D.reshape(len(times),-1)
u,s,v=np.linalg.svd(W,full_matrices=False)
for rank in (12,13,14,15,16,17,18,19,20,21,22):
 norms=np.max(abs(u[:,:rank]),axis=0)
 basis=(v[:rank]*(s[:rank]*norms)[:,None]).reshape(rank,-1,3)
 coef=u[:,:rank]/norms
 coef[[0,-1]]=0.
 recon=(coef@basis.reshape(rank,-1)).reshape(len(times),-1,3)
 err=_norm(D-recon)
 print(rank,'err mm',np.percentile(err,[80,95,99,100]).round(4),flush=True)
 if rank>=18 and err.max()<.21:break
sel=np.flatnonzero(_norm(basis).max(0)>.0001)
print('Selected vertices',len(sel))
np.savez_compressed(out/'poses.npz',ids=h.ids[sel].astype('i'),displacements=(basis[:,sel]*.001).astype('f'),frame=times.astype('f'),gain=coef.astype('f'))
problems=[]
e=np.load(out/'broad.npz')['142Expression']
for f in np.arange(864,1077.25,.25):
 i=int((f-852.)*2)
 u=(f-times[i])*2
 d=(recon[i]*(1.-u)+recon[i+1]*u)@h.U
 p=h.now+h.move*e[int((f-847)*4)]+d
 hit=field(h,p)
 if hit!='clean':problems.append((f,hit))
 if f in (961,969,978,982,986,992,1005,1013,1021):print(f,end=' ');report(h,p)
print('Rebuilt overlaps',problems)
from passive import records,repair
with np.load(out/'poses.npz') as z:
 pack=dict(z)
rest={}
for k,j,idx,p,q,e,t,mask in records():
 delta=repair(p,q,e,t,mask,1.)
 sel=_norm(delta)>1.e-7
 rest.setdefault(k,[]).append((idx[sel],delta[sel]))
for k,pairs in rest.items():
 ix,dis=zip(*pairs)
 ix=np.concatenate(ix)
 dis=np.vstack(dis)
 assert len(np.unique(ix))==len(ix)
 print('Relaxed',k,len(ix),_norm(dis).max())
 pack[f'rest{k}']=ix.astype('i')
 pack[f'fit{k}']=dis.astype('f')
np.savez_compressed(out/'poses.npz',**pack)
