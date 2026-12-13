"""World-space contact samples from the measured WEIR actions."""
import numpy as np
from pathlib import Path
import os
from probe import Data, IDS, move, unit
from ebb import PALM, ACTORS
TMP=Path(__file__).resolve().parent
ORDER=['Pelvis','Chest','Head','Upper arm.L','Upper arm.R','Forearm.L','Forearm.R','Hand centre.L','Hand centre.R','Shin.L','Shin.R','Toe centre.L','Toe centre.R','Neck','Hand.L','Hand.R']
def shallows(a,j,m):
 p=np.empty((len(j),16,3))
 p[:,0]=j[:,0]
 p[:,1]=j[:,3]+move(m[:,3],[0.,-.066,.089])
 p[:,2]=j[:,5]+move(m[:,5],[0.,-.037*a.size,.009*a.size])
 p[:,13]=j[:,4]
 for k,b in ((3,7),(5,8),(9,11),(14,9)):
  p[:,k:k+2]=j[:,[b,b+7]]
 for k,b,d in ((7,9,.84),(11,12,1.02)):
  bs=[b,b+7]
  p[:,k:k+2]=j[:,bs]+move(m[:,bs],d*a.bone[bs])
 return p
def marks(a):
 fixed={}
 panels={}
 v,w,sk=a.v,a.w,a.sk
 skin=np.zeros(len(v),bool)
 skin[a.tri[a.mat==0]]=True
 def choose(label,coord,target,mask):
  ix=np.where(mask)[0]
  fixed[label]=ix[np.argmin(np.linalg.norm(coord[ix]-target,axis=1))]
 def peak(label,coord,mask):
  ix=np.where(mask)[0]
  fixed[label]=ix[np.argmax(coord[ix])]
 def panel(label,mask):
  panels[label]=np.where(mask)[0]
 for j,s,side in [(9,1,'.L'),(16,-1,'.R')]:
  h=(v-sk[j,0])@PALM[s]*(103./a.lenb[j])
  u,l,n=h.T
  mask=(w[:,j]>.50)&skin
  choose('Palm'+side,h,(80,-8,12),mask)
  choose('Dorsum'+side,h,(80,-8,-30),mask)
  choose('Palm inside'+side,h,(75,-38,8),mask)
  choose('Palm outside'+side,h,(75,26,8),mask)
  choose('Palm base'+side,h,(35,-7,21),mask)
  choose('Knuckles'+side,h,(102,-13,-27),mask)
  for tag,lo,hi in [('Index',-63,-31),('Tip',-31,-5),('Ring',-5,21),('Pinky',21,56)]:
   peak(tag+side,u,mask&(lo<l)&(l<hi))
  peak('Thumb'+side,u-l+n,mask&(u<115)&(n>21))
  panel('Palm'+side,mask&(u>19)&(u<117)&(l>-56)&(n<31))
  panel('Hand'+side,mask)
  panel('Fingers'+side,mask&(u>117))
  p=(v-sk[j+3,0])*(1000./a.size)
  mask=(w[:,j+3]>.5)&skin
  choose('Heel'+side,p,(-3*s,63,-36),mask)
  peak('Toe'+side,-p[:,1],mask)
  p=(v-sk[j-1,0])*(1000./a.size)
  mask=(w[:,j-1]+w[:,j-2]>.5)&skin
  choose('Elbow'+side,p,(20*s,34,1),mask)
  panel('Elbow'+side,mask&(np.linalg.norm(p,axis=1)<82))
  panel('Forearm'+side,(w[:,j-1]>.5)&skin)
  p=(v-sk[j-2,0])*(1000./a.size)
  mask=(w[:,j-2]+w[:,j-3]>.5)&skin
  choose('Shoulder'+side,p,(51*s,17,42),mask)
  panel('Shoulder'+side,mask&(np.linalg.norm(p,axis=1)<121))
 h=(v-sk[5,0])*(1000./a.size)
 hd=(w[:,5]+w[:,20]>.5)&skin
 choose('Lip',h,(0,-133,16),hd)
 choose('Chin',h,(0,-130,-18),hd)
 choose('Nose',h,(0,-150,54),hd)
 peak('Crown',h[:,2],hd)
 return fixed,panels
def build(n,folder):
 a=Data(n)
 d=np.load(TMP/f'{folder}/{n}.npz')
 raw=np.load(TMP/f'{folder}/{n}-p.npy',mmap_mode='r')
 f=d['f']
 k=np.where((f>=1.)&(f<=162.)&(f*2==np.round(f*2)))[0]
 j=d['j'];m=d['m']
 fixed,panels=marks(a)
 names=np.array([*ORDER,*fixed,*[f'{tag} {side}' for tag in panels for side in ('low','high')]])
 assert len(set(names))==len(names)
 ix=np.full((len(k),len(names)),-1,np.int32)
 ix[:,16:16+len(fixed)]=np.array(list(fixed.values()))
 for i,(part,idx) in enumerate(panels.items()):
  first=16+len(fixed)+2*i
  vals=raw[k[:,None],idx,2]
  ix[:,first]=idx[vals.argmin(axis=1)]
  ix[:,first+1]=idx[vals.argmax(axis=1)]
 tips=ix[:,16:]
 pts=raw[k[:,None],tips]
 analytic=shallows(a,j,m)
 p=np.concatenate((analytic[k],pts),axis=1)
 assert np.isfinite(p).all()
 # Follow the actual material point at the current sample. At both
 # ends take the one-sided derivative into the take, so an extremal
 # marker changing identity never looks like a point moving at speed.
 ia=np.maximum(k-1,k[0]);ib=np.minimum(k+1,k[-1])
 dt=(24./(f[ib]-f[ia]))[:,None,None]
 v=np.empty_like(p)
 v[:,:16]=(analytic[ib]-analytic[ia])*dt
 v[:,16:]=(raw[ib[:,None],tips]-raw[ia[:,None],tips])*dt
 normal=np.stack([move(m[k,9],PALM[1][:,2]),move(m[k,16],PALM[-1][:,2])],axis=1)
 normals=unit(normal)
 wet=np.stack([(raw[k[:,None],panels['Hand'+side],2]<0.).mean(1) for side in ('.L','.R')],axis=1)
 assert np.min(np.linalg.norm(p[:,names=='Dorsum.L']-p[:,names=='Palm.L'],axis=-1))>.008
 return dict(p=p.astype('f'),index=ix,material_vel=v.astype('f'),normal=normals.astype('f'),wet=wet.astype('f')),names,f[k]
def main():
 out=dict(ids=np.array(IDS,np.int32),objects=np.array(list(ACTORS.values())))
 for folder,mark in [('original','old'),('revised','new')]:
  rows=[]
  for n in IDS:
   row,names,f=build(n,folder)
   if 'names' in out:
    assert np.array_equal(out['f'],f) and np.array_equal(out['names'],names)
   else:out.update(names=names,f=f.astype('f'))
   rows.append(row)
  for label in rows[0]:
   key=mark if label=='p' else f'{mark}_{label}'
   out[key]=np.stack([r[label] for r in rows])
 assert np.allclose(out['f'],np.arange(1.,162.01,.5))
 for label in ('','_normal','_wet','_index','_material_vel'):
  assert np.array_equal(out['new'+label][:,f>=120.],out['old'+label][:,f>=120.]),label
 print('Landmarks',dict(enumerate(names)))
 print('Shapes',[(k,v.shape) for k,v in out.items()])
 for j,n in enumerate(IDS):
  print('Bather',n)
  for name in ('Lip','Palm.L','Palm.R','Tip.L','Tip.R','Hand.L high','Hand.R high','Hand.L low','Hand.R low'):
   z=out['new'][j,:,list(names).index(name),2]
   sl=f<=80
   print(name, np.round(z[sl].min(),4),np.round(z[sl].max(),4),'crossings',f[1:][np.diff(z>0.)])
 target=os.getenv('CATALOG','contact')
 tmp=TMP/'writing.npz'
 np.savez_compressed(tmp,**out)
 tmp.replace(TMP/(target+'.npz'))
 print('Wrote',target,'bytes',(TMP/(target+'.npz')).stat().st_size)
if __name__=='__main__':main()
