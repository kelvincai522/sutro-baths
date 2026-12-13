"""Tailoring fitted before the armature. Preserve wrist movements and stitch bands into
the precise boundary of the flared sleeve. Units in metres in the bind pose."""
from pathlib import Path
from math import sin,cos,pi
import numpy as np
def norm(v):
 return np.maximum(np.linalg.norm(v,axis=-1),1e-9)
def unit(v):
 return v/norm(v)[...,None]
def ease(t):
 t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def shape(a):
 d=a.src;old=a.body.copy();p=old.copy()
 cloth=a.original.index('cloth')
 part=np.unique(a.faces0[np.isin(a.material,[cloth,a.original.index('shirt')])])
 w=d['w'].astype(float)/255.
 e=a.faces0[a.material==cloth]
 e=np.vstack((e[:,[0,1]],e[:,[1,2]],e[:,[2,0]]))
 un,idx,c=np.unique(np.sort(e,axis=1),return_index=True,return_counts=True,axis=0)
 bound=e[idx[c==1]]
 for k,sig in [(7,1),(14,-1)]:
  shoulder,elbow=a.skel[k].astype(float)
  wrist=a.skel[k+1,1].astype(float)
  d1=unit(elbow-shoulder);d2=unit(wrist-elbow);d3=unit(a.skel[k+2,1]-wrist)
  L1=norm(elbow-shoulder);L2=norm(wrist-elbow)
  total=w[:,k:k+3].sum(axis=1)
  n=part[total[part]>.10]
  t=(old[n]-shoulder)@d1;f=(old[n]-elbow)@d2
  arm=old[n]-shoulder-t[:,None]*d1;fore=old[n]-elbow-f[:,None]*d2
  # Reduce the extra volume in the lower sleeves. Gently ease the fullness
  # around the elbows. Leave the puff at the top of the women's sleeves.
  amt=ease((t-L1+f+.157)/.314)
  main=ease((total[n]-.117)/.58)
  cap=np.where(a.female,.085,.145)+(.092 if a.female else .054)*ease((t/L1-.22)/.71)
  gradual=.162+.114*ease((f/L2-.092)/.877)
  r=norm(fore)
  # The last few cm are gathered over a stiff cotton band round the wrist.
  bias=(.0392 if a.female else .0449)*a.scale
  pos=(f-L2)/a.scale
  gather=ease((pos+.084)/.073)
  target=(1.-gather)*(1.-gradual)*r+gather*(bias+.116*(r-.056*a.scale))
  angle=(old[n,0]*sig*.607+old[n,2]*.51+old[n,1]*.33)
  target+=a.scale*(1-gather*.85)*(.00191*np.sin(219*f+106*angle+np.sin(187*f))+.00125*np.cos(86*f-114*angle))*np.exp(-((f-.154)/.148)**2)
  up=cap[:,None]*arm;lo=(1.-target/r)[:,None]*fore
  move=main[:,None]*((1.-amt[:,None])*up+amt[:,None]*lo)
  p[n]-=move
  # Close the raw edge with an exact seam and build a fresh linen cuff.
  cd=(p-wrist)@d2;rr=norm(p-wrist-cd[:,None]*d2)
  border=bound[(cd[bound[:,0]]>-.039)&(cd[bound[:,0]]<.048)&(rr[bound[:,0]]<.073)&(total[bound[:,0]]>.43)]
  assert len(border)>=18 and set(border[:,0])==set(border[:,1]),(a.idx0,k,len(border))
  seq={int(y):int(x) for x,y in border}
  i=int(border[0,0]);edge=[]
  while i not in edge:edge.append(i);i=seq[i]
  assert len(edge)==len(border)
  edge=np.array(edge);count=len(edge)
  v=p[edge]-wrist;along=cd[edge,None];u=unit(v-along*d2)
  base=w[edge].copy();shift=along.mean()
  # The inner band tapers inward, with a little roll where the cuff doubles back.
  # All ranks stay continuous under twisting by the forearm and hand bones.
  z0=.0066*a.scale+shift;rank=[];weight=[];mt=[]
  for rad,z,twist,col in [(0.,0.,0.,'lining'),(.973,-.0024,0.,'lining'),(.875,-.0048,.035,'lining'),(.867,-.0029,.04,'linen'),(.851,.0065,.112,'linen'),(.838,.011,.161,'linen'),(.829,.012,.18,'linen'),(.786,.0125,.187,'linen'),(.763,.0106,.163,'linen'),(.752,-.005,.064,'linen'),(.625,-.014,.047,'lining')]:
   hand=np.zeros_like(base);hand[:,k+2]=1.
   wt=base*(1.-twist)+hand*twist
   if rad:
    end=along*(.18 if twist>.02 else .94)+shift*(.82 if twist>.02 else .06)
    dv=(u*(rad*(bias+.023*(rr[edge,None]-.044*a.scale))))+(end+z*a.scale)*d2
   else:dv=v+d2*.0001
   rank.append(wrist+dv);weight.append(wt);mt.append(col)
  i=np.arange((len(rank)-1)*count);j=np.where(i%count==count-1,i+1-count,i+1)
  color=np.repeat([a.idx(line) for line in mt[:-1]],count)
  a.add(np.vstack(rank),np.column_stack((i,j,j+count,i+count)),np.vstack(weight),color)
  # Single brass fastening at the outside of the sleeve.
  normal=unit(np.cross(d2,np.array([0.,1.,0.]))*sig)
  if normal[2]<0:normal=-normal
  for j in range(2 if a.meta['coat'] else 1):
   pos=-(.018+j*.012)*a.scale
   pt=wrist+pos*d2+normal*(bias+.0016+.0034*j)
   axis=np.column_stack((d2,np.cross(normal,d2),normal))
   a.ellipsoid(pt,a.scale*np.array([.0052,.005,.0028]),a.bones[k+1],'stud',10,5,axis)
  assert np.max(norm(p[n]-old[n]))<.041,(a.idx0,k,np.max(norm(p[n]-old[n])))
 a.fit=(p-old).astype('f')
 return a.fit
