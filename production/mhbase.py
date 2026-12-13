"""Re-fit a neutral MakeHuman mesh to each adult ensemble model and reduce the skeleton."""
import numpy as np,json,sys,os,math
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot
from math import sin,cos,pi
base=Path('assets/mh')
@lru_cache(None)
def readobj(filename):
 verts=[];uv=[];faces=defaultdict(list);group='mesh'
 for line in open(filename):
  s=line.strip().split()
  if not s:continue
  if s[0]=='v':verts.append(list(map(float,s[1:4])))
  elif s[0]=='vt':uv.append(list(map(float,s[1:3])))
  elif s[0]=='g':group=s[1]
  elif s[0]=='f':
   f=[[int(k)-1 for k in t.split('/')[:2]] for t in s[1:]]
   faces[group].append(f)
 return np.array(verts),np.array(uv),faces
src,uv,faces=readobj(base/'base.obj')
skel=json.load(open(base/'default.mhskel'))
wfile=json.load(open(base/'default_weights.mhw'))['weights']
@lru_cache(None)
def target(name):
 t=np.loadtxt(base/(name+'.target'))
 r=np.zeros_like(src)
 r[t[:,0].astype(int)]=t[:,1:]
 return r
def zup(a):
 return np.stack((a[:,0],-a[:,2],a[:,1]),axis=1)
def joint_locs(v):
 return {k:np.mean(v[idx],axis=0) for k,idx in skel['joints'].items()}
def bone_ends(v):
 j=joint_locs(v)
 return {k:np.array([j[bone['head']],j[bone['tail']]]) for k,bone in skel['bones'].items()}
def fitted(sex='male',skin='caucasian',age=.08):
 v=src.copy()
 for pop in (['caucasian','asian','african'] if isinstance(skin,list) else [skin]):
  w=skin[['caucasian','asian','african'].index(pop)] if isinstance(skin,list) else 1
  v+=w*((1-age)*target(pop+'-'+sex+'-young')+age*target(pop+'-'+sex+'-old'))
 return v
def norm(v):
 m=zup(v*.1)
 m[:,2]-=m[:13380,2].min()
 return m
if __name__=='__main__':
 v=norm(fitted());print('shape',v.shape)
 for k in ['body','helper-tights','helper-skirt','helper-hair']:
  f=faces[k];vi=sorted(set(t[0] for pair in f for t in pair))
  print(k,len(f),len(vi),vi[0],vi[-1],v[vi].min(axis=0),v[vi].max(axis=0))
 print('groups',len(wfile))
 for k,(a,b) in bone_ends(v).items():
  if not any(key in k for key in ['finger','toe','.R','oris','oculi','levator','muscle','temporalis','special','tongue','lid','levator','temporalis','alae','teeth','glabella','lip','risor','zygomatic','buccinator','depressor']):print(k,np.round(a,3),np.round(b,3),skel['bones'][k]['parent'],len(wfile.get(k,[])))
 print('tights weights',len([i for w in wfile.values() for i,s in w if i>=15344]))

BONES=['Pelvis','Lumbar','Ribs','Chest','Neck','Head']
PARENT=[-1,0,1,2,3,4]
BONE_MAP={'root':'Pelvis','spine05':'Lumbar','spine04':'Lumbar','spine03':'Lumbar','spine02':'Ribs','spine01':'Chest','neck01':'Neck','neck02':'Neck','neck03':'Head'}
for side in ('.L','.R'):
 for name,par in [('Collar','Chest'),('Upper arm','Collar'),('Forearm','Upper arm'),('Hand','Forearm'),('Thigh','Pelvis'),('Shin','Thigh'),('Foot','Shin')]:
  PARENT.append(BONES.index(par if par in ['Chest','Pelvis'] else par+side))
  BONES.append(name+side)
 for k,keys in {'Chest':['breast'],'Pelvis':['pelvis'],'Collar':['clavicle','shoulder01'],'Upper arm':['upperarm01','upperarm02'],'Forearm':['lowerarm01','lowerarm02'],'Hand':['wrist'],'Thigh':['upperleg01','upperleg02'],'Shin':['lowerleg01','lowerleg02'],'Foot':['foot']}.items():
  for key in keys:BONE_MAP[key+side]=k if k in ('Chest','Pelvis') else k+side
 for k in wfile.keys():
  if not k.endswith(side):continue
  if 'toe' in k:BONE_MAP[k]='Foot'+side
  if 'finger' in k or 'carpal' in k:BONE_MAP[k]='Hand'+side
BONES.extend(['Jaw','Lids upper','Lids lower','Eye.L','Eye.R'])
PARENT.extend([5]*5)
for k in ['jaw','oris01','oris07.L','oris07.R','special04']:BONE_MAP[k]='Jaw'
for side in ['.L','.R']:
 BONE_MAP['orbicularis03'+side]='Lids upper'
 BONE_MAP['orbicularis04'+side]='Lids lower'
def weights():
 w=np.zeros((len(src),len(BONES)))
 for k,fs in wfile.items():
  if not fs:continue
  u=BONES.index(BONE_MAP.get(k,'Head'))
  ix,v=np.array(fs).T
  np.add.at(w[:,u],ix.astype('i'),v)
 w[w.sum(axis=1)<.01,0]=1
 return w/w.sum(axis=1,keepdims=True)
W=weights()
def skeleton(v):
 orig=bone_ends(v)
 h=(orig['upperleg01.L'][0]+orig['upperleg01.R'][0])*.5
 def hb(name):return orig[name][0]
 lines=[[h,h+[0,0,.11]],[h,hb('spine02')],[hb('spine02'),hb('spine01')],[hb('spine01'),hb('neck01')],[hb('neck01'),hb('neck03')],[hb('neck03'),orig['head'][1]]]
 for k in ['.L','.R']:
  def h1(t):return hb(t+k)
  for u,t in [('clavicle','upperarm01'),('upperarm01','lowerarm01'),('lowerarm01','wrist'),('wrist','metacarpal3'),('upperleg01','lowerleg01'),('lowerleg01','foot')]:
   lines.append([h1(u),h1(t) if u!='wrist' else orig[t+k][1]])
  lines.append([h1('foot'),h1('foot')+[0,-.151,-.014]])
 eye=orig['eye.L'][0];o=np.array([0,eye[1],eye[2]])
 jaw=orig['jaw'][0]
 lines.extend([[jaw,jaw+[0,-.066,-.022]],[o,o+[0,-.02,.01]],[o,o+[0,-.02,-.01]],[eye,eye+[0,-.027,0]],[orig["eye.R"][0],orig["eye.R"][0]+[0,-.027,0]]])
 return np.array(lines)
@lru_cache(None)
def load_accessory(name):
 path=base/'sys'/name/Path(name).name
 _,uv,fs=readobj(path.with_suffix('.obj'))
 lines=open(path.with_suffix('.mhclo')).read().splitlines()
 start=next(i+1 for i,s in enumerate(lines) if s.startswith('verts '))
 n=len(_)
 aux=[s for s in lines[start:] if s.strip() and s.split()[0].isdigit()][:n]
 if len(aux[0].split())==1:
  ix=np.array([int(s) for s in aux])
  w=None
 else:
  numbers=np.array([list(map(float,s.split()[:9])) for s in aux])
  ix=numbers[:,:3].astype(np.int32);w=numbers[:,3:]
 axes=[next(s.split()[1:] for s in lines if s.startswith(t+'_scale')) for t in ['x','y','z']]
 faces=np.array([f for a in fs.values() for f in a])
 return ix,w,axes,faces[:,:,0],uv[faces[:,:,1]]
def attach(v,name,trans):
 ix,w,ax,f,uv=load_accessory(name)
 if w is not None:
  sc=np.array([abs(v[int(i),j]-v[int(k),j])/float(d) for j,(i,k,d) in enumerate(ax)])
  verts=(v[ix]*w[:,:3,None]).sum(axis=1)+w[:,3:]*sc
 else:verts=v[ix]
 return trans(verts),f,uv
def morph(sex,skin,age,muscle,body):
 v=fitted(sex,skin,age)
 for w,ma in [(1-abs(muscle),'average'),(abs(muscle),'max' if muscle>=0 else 'min')]:
  for w2,wt in [(1-abs(body),'average'),(abs(body),'max' if body>=0 else 'min')]:
   if (ma,wt)==('average','average') or w*w2<.001:continue
   v+=w*w2*target('universal-'+sex+'-young-'+ma+'muscle-'+wt+'weight')
 return v
