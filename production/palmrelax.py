"""Deform the pads with a local rigidity prior. Preserve the relative size of each phalanx."""
import numpy as np
import scipy.sparse as sp
def relax(before,target,active,tris,mov,steps=53):
 live=active>.014
 sub=np.where(live)[0]
 back=np.full(len(active),-1)
 back[sub]=np.arange(len(sub))
 e=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])
 e=np.unique(np.vstack([e,e[:,::-1]])[np.concatenate([live[e[:,0]],live[e[:,1]]])],axis=0)
 i=back[e[:,0]];j=back[e[:,1]]
 n=len(sub)
 p=before[e[:,0]]-before[e[:,1]]
 length=np.linalg.norm(p,axis=1)
 w=1./(1.+(length/.007)**2)
 A=sp.csr_matrix((w,(i,np.arange(len(i)))),shape=(n,len(i)))
 pos=before.copy()
 pos[sub]=target[sub]
 base=target[sub];ref=before[sub];free=active[sub]
 d=np.maximum(np.abs(base[:,1])-.08,base[:,2])
 touch=d<.002
 # Fit the pads against the top, dissolve as the mesh meets the sleeve.
 lock=(1.-free)**2*37.+.023+.33*touch+.143*(ref[:,1]<-.135)
 diag=np.ravel(A@np.ones(len(i)))+lock
 ok=(j>=0)
 G=sp.diags(diag,format='csc')-sp.csc_matrix((w[ok],(i[ok],j[ok])),shape=(n,n))
 solve=sp.linalg.splu(G).solve
 fixa=base*lock[:,None]+(A[:,~ok]@before[e[~ok,1]])
 for step in range(steps):
  b=pos[e[:,0]]-pos[e[:,1]]
  B=(A@np.einsum('ij,ik->ijk',b,p).reshape(len(i),9)).reshape(n,3,3)
  U,_,VT=np.linalg.svd(B)
  mat=U@VT
  U[np.linalg.det(mat)<0,:,-1]*=-1.
  mat=U@VT
  mat=np.concatenate([mat,np.eye(3)[None,:,:]])
  rot=(mat[i]+mat[j])*.5
  rhs=fixa+A@np.einsum('ijk,ik->ij',rot,p)
  y=solve(rhs)
  for pose in [0.,-.715,.285]:
   m=y+mov[sub]*pose
   near=(free>.87)&(m[:,1]>-.081)&(m[:,2]<.000329)
   up=np.where(m[:,1]>-.08,.000329,np.maximum(-.002,2.329*(m[:,1]+.08)+.000329))
   y[near,2]+=np.maximum(up[near]-m[near,2],.0)
  pos[sub]=y
 return pos-before
