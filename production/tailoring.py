"""Wardrobe, swimsuits and accessories. All pattern pieces are modelled for this scene."""
from mhbase import *
from scipy import sparse
from pathlib import Path
import random,hashlib,time
TAU=pi*2
H=1.7455
out=Path('geometry/people');out.mkdir(exist_ok=True)
def mat_v(s):
 if type(s)==str:
  r=np.zeros(len(BONES));r[BONES.index(s)]=1.;return r
 return s
def smoothstep(x):
 x=np.clip(x,0,1)
 return x*x*(3-2*x)
def unit(a):
 a=np.asarray(a)
 return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def split_quads(f):
 if f.shape[1]==3:return f
 return f[:,[0,1,2,0,2,3]].reshape(-1,3)
def trivec(f):
 return np.asarray(f)[:,[0,1,2,0,2,3]].reshape(-1,3,2)
def normals(v,f):
 a,b,c=(v[f[:,i]] for i in range(3))
 r=np.cross(b-a,c-a)
 total=np.zeros_like(v)
 for i in range(f.shape[1]):
  np.add.at(total,f[:,i],r)
 return unit(total)
def adjacent(n,f):
 i=f.ravel();j=np.roll(f,-1,axis=1).ravel()
 a=sparse.coo_array((np.ones(len(i)),(i,j)),shape=(n,n))
 a=(a+a.T).tocsr()
 return sparse.diags(1/np.maximum(1,np.asarray(a.sum(1)).ravel()))@a
def refine(a,f,amt=.40):
 # split quads, shared edge midpoints and smooth
 n=len(a)
 edges=np.stack((f,np.roll(f,-1,axis=1)),axis=2).reshape(-1,2)
 edges=np.sort(edges,axis=1)
 e,idx=np.unique(edges,return_inverse=True,axis=0)
 eidx=idx.reshape(-1,4)+n
 cidx=np.arange(len(f))+n+len(e)
 out=np.vstack((a,a[e].mean(axis=1),a[f].mean(axis=1)))
 faces2=np.concatenate([np.column_stack((f[:,i],eidx[:,i],cidx,eidx[:,i-1])) for i in range(4)])
 if amt>0:
  A=adjacent(len(out),faces2)
  out=out*(1-amt)+amt*(A@out)
 return out,faces2
class Figure:
 def __init__(self):
  self.p=[];self.w=[];self.uv=[];self.faces=[];self.mi=[]
  self.materials=[];self.n=0
 def idx(self,name):
  if name not in self.materials:self.materials.append(name)
  return self.materials.index(name)
 def add(self,v,f,w,m,u=None):
  v=np.array(v)
  f=np.array(f,int)
  if len(f)<1:return
  ww=mat_v(w)
  if ww.ndim==1:ww=np.broadcast_to(ww,(len(v),len(ww)))
  if u is None:u=v[:,:2]
  if u.ndim==2:u=u[f]
  if type(m)==str:m=np.full(len(f),self.idx(m),np.int32)
  else:m=np.asarray(m,dtype=np.int32)
  if f.shape[1]==4:
   f=split_quads(f);u=trivec(u);m=np.repeat(m,2)
  self.p.append(v);self.w.append(ww);self.uv.append(u);self.faces.append(f+self.n)
  self.mi.append(m)
  self.n+=len(v)
 def rings(self,rows,w,m,res=24,flute=None,axis=None,origin=None,shade=None):
  k=len(rows)
  t=np.linspace(0,TAU,res,endpoint=False)
  p=[];weight=[];col=[]
  for j,row in enumerate(rows):
   z,rx,ry,cx,cy=row
   ss=1. if flute is None else flute(j,t)
   a=np.column_stack((cx+rx*np.sin(t)*ss,cy-ry*np.cos(t)*ss,np.full(res,z)))
   if axis is not None:a=a@np.asarray(axis).T
   if origin is not None:a+=np.asarray(origin)
   p.append(a)
   if callable(w):weight.append(w(j,t,a))
   if j<k-1:col.extend([self.idx(shade(j) if shade else m)]*res)
  i=np.arange((k-1)*res);t=np.where(i%res==res-1,i-res+1,i+1)
  f=np.column_stack((i,t,t+res,i+res))
  self.add(np.concatenate(p),f,np.vstack(weight) if weight else w,col)
 def ellipsoid(self,c,rs,w,m,res=16,n=9,axis=None):
  self.rings([(sin(a)*rs[2],cos(a)*rs[0],cos(a)*rs[1],0,0) for a in np.linspace(-pi*.5+.002,pi*.5-.002,n)],w,m,res,axis=axis,origin=c)
 def tube(self,points,r,w,m,n=8):
  p=np.array(points);s=unit(np.gradient(p,axis=0))
  aux=np.array([0.,0.,1.]) if abs(s[0,2])<.89 else np.array([0.,1.,0.])
  u=unit(np.cross(s,aux));v=unit(np.cross(s,u))
  theta=np.linspace(0,TAU,n,endpoint=False)
  a=(p[:,None]+r*(u[:,None]*np.cos(theta)[None,:,None]+v[:,None]*np.sin(theta)[None,:,None])).reshape(-1,3)
  i=np.arange((len(p)-1)*n);t=np.where(i%n==n-1,i-n+1,i+1)
  self.add(a,np.column_stack((i,t,t+n,i+n)),w if type(w)==str else np.repeat(w,n,axis=0),m)
 def save(self,name,sk,meta):
  v=np.concatenate(self.p);w=np.concatenate(self.w);u=np.concatenate(self.uv);f=np.concatenate(self.faces);m=np.concatenate(self.mi)
  ids,idx=np.unique(f.reshape(-1),return_inverse=True)
  f=idx.reshape(-1,3);v=v[ids];w=w[ids]
  ok=(f[:,0]!=f[:,1])&(f[:,0]!=f[:,2])&(f[:,1]!=f[:,2])
  f=f[ok];m=m[ok];u=u[ok]
  w[w<.003]=0;w=w/np.maximum(.0001,w.sum(axis=1,keepdims=True))
  assert np.min(w.sum(axis=1))>.98
  pelvis=sk[0,0].copy()
  meta.update(height=float(meta['height']),hip=pelvis.tolist())
  np.savez(out/(name+'.npz'),v=np.array(v-pelvis,dtype='f'),f=np.array(f,dtype='i'),w=np.uint8(np.round(w*255)),uv=np.array(u,dtype='f'),mi=np.array(m,dtype='i'),materials=self.materials,bones=BONES,parents=PARENT,sk=(sk-pelvis).astype('f'),meta=json.dumps(meta))
  return name,len(v),len(f)
def extract(geo,v,w,f,attr,fn,uv,region=0,lo=.0,hi=100.):
 # Clip a garment along a continuous fitted hem rather than following mesh edges.
 # Original vertices and boundary intersections are shared to keep normals continuous.
 f=split_quads(f);sd=attr[f]
 inner=((sd>=lo)&(sd<=hi)).all(axis=1)
 cross=np.where(~inner&(sd.max(axis=1)>lo)&(sd.min(axis=1)<hi))[0]
 extra=[];new=[];edges={};n=len(v)
 for fi in cross:
  poly=list(f[fi])
  for k,cut in enumerate([lo,hi]):
   out=[]
   for a,b in zip(poly,poly[1:]+poly[:1]):
    def sig(i):return attr[i] if i<n else extra[i-n][3]
    va,vb=sig(a),sig(b)
    aa=va>=cut if k==0 else va<=cut;bb=vb>=cut if k==0 else vb<=cut
    if aa:out.append(a)
    if aa!=bb:
     key=(min(a,b),max(a,b),k)
     if key not in edges:
      frac=(cut-va)/(vb-va)
      def coord(i):return (v[i],w[i],uv[i]) if i<n else extra[i-n][:3]
      m=[p+(q-p)*frac for p,q in zip(coord(a),coord(b))]
      edges[key]=len(extra)+n;extra.append((*m,cut))
     out.append(edges[key])
   poly=out
  for i in range(1,len(poly)-1):new.append((poly[0],poly[i],poly[i+1]))
 if len(new):
  f=np.vstack([f[inner],new])
  v=np.vstack((v,np.array([a[0] for a in extra])));w=np.vstack((w,np.array([a[1] for a in extra])));uv=np.vstack((uv,np.array([a[2] for a in extra])))
 else:f=f[inner]
 if not len(f):return
 mt=fn(v[f].mean(axis=1),uv[f].mean(axis=1),geo) if callable(fn) else fn
 geo.add(v,f,w,mt,uv)
def part(group,v):
 ff=np.array(faces[group],dtype='i')
 ids,idx=np.unique(ff[:,:,0].ravel(),return_inverse=True)
 return v[ids],idx.reshape(-1,4),W[ids],uv[ff[:,:,1]],ids
ref=norm(fitted())
def body_accessory(geo,srcv,trans,name,material):
 verts,fs,tex=attach(srcv,name,trans)
 if material=='eye':
  w=np.where((verts[:,0]>0)[:,None],mat_v('Eye.L')[None],mat_v('Eye.R')[None])
 else:w='Head'
 geo.add(verts,fs,w,material,tex)
def weight_sum(w,bones):
 return sum(w[:,i] for i,k in enumerate(BONES) if k.split('.')[0] in bones)
def uniform_shape(geo,v,sk,info):
 sex=info['sex'];woman=sex=='female';bathing=info['kind']=='bather'
 height=info['height']
 p,f,w,_,ids=part('helper-tights',v)
 canonical=ref[ids]
 g,f=refine(np.column_stack([p,canonical,w]),f,.68)
 p,c,w=g[:,:3],g[:,3:6],g[:,6:]
 x=np.abs(c[:,0]);y=c[:,1];z=c[:,2]
 arm=weight_sum(w,['Upper arm','Forearm','Hand'])
 hand=weight_sum(w,['Hand'])
 knee=weight_sum(w,['Shin','Foot'])
 leg=weight_sum(w,['Thigh','Shin','Foot'])
 cl=weight_sum(w,['Collar'])
 side=np.sign(p[:,0])
 A=adjacent(len(p),f)
 n=normals(p,f)
 # Ease and folds derived from the cut and joint position
 scale=height/H
 seam=np.minimum(.011,.021*leg+.0048)*scale
 uni=p.copy()
 wr=np.sin(72*z+np.sin(31*x+16*y+1.3*np.sin(8*z))*1.27+1.02*np.sin(26*y-15*x))+.46*np.sin(154*z+55*y+np.sin(53*x))
 wr*=.00082+.00231*np.exp(-((z-1)/.113)**2)+.0015*np.exp(-((z-.825)/.062)**2)
 refsk=skeleton(ref)
 ur=refsk[7];fr=refsk[8]
 vp=np.column_stack((x,y,z))
 dist=(vp-ur[0])@unit(ur[1]-ur[0])
 fend=(fr[1]-vp)@unit(fr[1]-fr[0])
 if bathing:
  puff=(.0048 if not woman else .0095)+.00353*leg
  puff+=.0063*np.exp(-((z-.865)/.051)**2)+.0015*np.cos(117*x+43*y+1.88*z)
  if woman:puff+=.02*arm**.7*np.exp(-((z-1.361)/.111)**2)
  tail=.498 if woman else info['hem']
  lo=z-tail
  if woman:
   sleeve=.117-(1.236-z)
   lo=np.minimum(lo,np.where(arm>.012,.214-dist,.3))
   neck=(np.sqrt((x/.081)**2+(np.minimum(z-1.515,0)/np.where(y<-.023,.142,.076))**2)-1)*.084
   field=np.minimum(lo,neck)
  else:
   neck=(np.sqrt((x/.091)**2+(np.minimum(z-1.519,0)/np.where(y<-.018,.196,.106))**2)-1)*.104
   edge=np.minimum(.184-.023*np.exp(-((z-1.346)/.089)**2)-x,(.315-arm)*.208)
   edge=np.maximum(edge,np.minimum((1.275-z)*.95,(.269-arm)*.172))
   top=np.minimum(neck,np.where((z>1.174)|(arm>.175),edge,1))
   field=np.minimum(lo,top)
  puff+=.00375*np.exp(-((lo-.021)/.038)**2)
  p+=(puff+wr)[:,None]*scale*n
  p=.61*p+.39*(A@p)
  p[:,1]-=.0061*(y<-.01)*np.exp(-((z-.844)/.071)**2)*np.exp(-(x/.089)**2)
  def pick(mid,uvl,geo):
   ma=np.full(len(mid),geo.idx('cloth'))
   a=uvl[:,0];b=uvl[:,1]
   label=(a>-.04)&(a<1.04)&(b>-.064)&(b<1.04)&(mid[:,1]<-.076*scale)
   if info.get('logo'):ma[label]=geo.idx('logo')
   return ma
  logo=np.column_stack((.5+c[:,0]/.231,(z-1.177)/.096))
  width=.0115 if info['piping'] else .0061
  extract(geo,p,w,f,field,pick,logo,lo=width)
  extract(geo,p,w,f,field,'piping' if info['piping'] else 'cloth',logo,lo=0,hi=width)
 else:
  # Edwardian woolens, gathered sleeves, cuffs and full trouser legs
  neck=(np.sqrt((x/.064)**2+(np.minimum(z-1.522,0)/.061)**2)-1)*.077
  field=np.minimum(np.minimum(z-.083,neck),np.where(arm>.205,fend+.005,.257))
  field=np.minimum(field,np.where((arm>.215),(.72-hand)*.31,.27))
  puff=.012+.004*arm+.008*knee+.009*leg+.006*np.exp(-((z-1.045)/.186)**2)
  puff+=.005*arm*np.exp(-((dist-.243)/.082)**2)*np.sin(119*z+57*x+22*y)
  # Gathered leg-of-mutton sleeves and turn of the cloth at the elbow.
  pleat=1+.146*np.cos(11*np.arctan2(y+.022,x-.245)+19*z)
  puff+=(.044+.008*(int(info['name'][3])%3))*pleat*arm**.81*np.exp(-((z-1.372)/.099)**2) if woman else .006*arm
  puff+=arm*(.005+.004*np.sin(103*z+45*y+6*np.sin(33*x)))*np.exp(-((dist-.202)/.11)**2)
  puff+=(1.-arm)*.0043*np.cos(131*x+6*y+4*z)*np.exp(-((z-1.133)/.119)**2)
  p+=(puff+wr*.86+.0012*np.sin(112*x+21*y-13*z))[:,None]*scale*n
  p=.48*p+.52*(A@p)
  # Tapered trousers. The pressed shell relaxes at each knee and covers the shoe tops.
  span=np.clip((.76-z)/.66,0,1)
  ak=sk[12,0];kn=sk[11,0];th=sk[10,0]
  mid=kn+(ak-kn)*((.512-z)/.439)[:,None]
  mid=np.where((z>.512)[:,None],kn+(th-kn)*((z-.512)/.421)[:,None],mid)
  delta=p[:,:2]-np.column_stack((side*mid[:,0],mid[:,1]))
  radius=np.linalg.norm(delta,axis=1)
  rad=.084+.010*np.cos(2*span)+.011*np.exp(-((z-.17)/.088)**2)+.0034*np.sin(83*z+12*x+5*y)+.0044*(body_width:=info['mass'])
  q=smoothstep((.737-z)/.274)
  prefer=unit(delta)*np.column_stack((rad*.914,rad*1.107))
  p[:,:2]+=q[:,None]*(prefer*scale-delta)*.904
  # Finer folds collect above the cuff.
  p[:,2]+=.0045*np.exp(-((z-.145)/.078)**2)*np.sin(94*y+27*x)
  # A cut shirtfront in the lapels, shared boundaries on the two shells.
  tex=np.column_stack((c[:,0],z))
  shirt=(z-1.089)*.23-x
  cut=np.minimum(shirt,np.minimum(1.465-z,-y-.065))
  field=np.minimum(field,np.where((arm>.15),.32,(-cut if info['coat'] else .27)))
  def pick(mid,uvl,geo):
   z=uvl[:,1]
   ma=np.full(len(z),geo.idx('cloth'))
   ma[z<1.01]=geo.idx('pants')
   if woman:
    cm=abs(uvl[:,0])
    yoke=z-1.296-cm*.538
    if int(info['name'][-2:])%2:ma[(yoke>.0)&(cm<.183)]=geo.idx('shirt')
    ma[(yoke>-.027)&(yoke<-.016)&(cm<.195)]=geo.idx('ribbon')
   return ma
  cuff=np.minimum(np.minimum(z-.083,neck),np.where(arm>.205,fend+.005,.257))
  extract(geo,p,w,f,field,pick,tex,lo=.0001)
  extract(geo,p+.00062*n,w,f,cuff,'shirt',tex,lo=0,hi=.012)
  if info['coat']:extract(geo,p+.0001*n,w,f,cut,'shirt',tex,lo=-.0002)
  # Garment coordinates for buttons and lapels.
  torso=(z>.92)&(z<1.516)&(x<.192)&(y<-.041)&(arm<.07)
  geo.tail=(p[torso],w[torso],c[torso])
def skin(geo,v,sk,meta):
 p,f,w,u,idx=part('body',v)
 c=ref[idx];x=np.abs(c[:,0]);z=c[:,2];arm=weight_sum(w,['Upper arm','Forearm','Hand'])
 if meta['kind']=='bather':
  if meta['sex']=='male':keep=(z>1.244)|(arm>.036)|(z<meta['hem']+.054)
  else:keep=(z>1.291)|(arm>.22)|(z<.554)
 else:
  keep=(z>1.421)|(weight_sum(w,['Hand'])>.047)|(x>.448)|(z<.115)
 inside=keep[f].any(axis=1)
 if meta['kind']=='spectator':
  which=np.where(z[f].mean(axis=1)<.15,geo.idx('shoes'),geo.idx('skin'))
  p=p.copy()
  ft=z<.119
  p[ft,2]=np.maximum(.007,p[ft,2]*1.136)
  geo.add(p,f[inside],w,which[inside],u[inside])
 else:
  if meta['sex']=='female' and meta['stockings']:
   ma=np.where(z[f].mean(axis=1)<.666,geo.idx('pants'),geo.idx('skin'))
  else:ma=np.full(len(f),geo.idx('skin'))
  geo.add(p,f[inside],w,ma[inside],u[inside])
def skirt(geo,v,sk,info):
 p,f,w,u,ids=part('helper-skirt',v)
 c=ref[ids];x,y,z=c.T
 full=info['kind']=='spectator'
 hem=info['hem'] if not full else .138
 height=info['height'];scale=height/H
 rad=unit(np.column_stack([p[:,0],p[:,1]+.024,np.zeros(len(p))]))
 th=np.arctan2(x,-y-.022)
 fall=np.clip((1.072-z)/(1.072-hem),0,1)
 drape=(.021+(.12 if full else .07)*fall**1.05+.008*fall*np.sin(7*th+1.441)+(.0039+fall*.018)*(np.sin(17*th+.61*fall)+.38*np.sin(23*th-.891*fall)))
 p+=rad*scale*(drape+.011*np.exp(-((z-1.052)/.049)**2))[:,None]
 p[:,2]+=scale*fall*(.011*np.cos(th*4)+.006*np.cos(th*9))
 # Average the thigh weights across the hem, retaining the fold at the knee.
 left=smoothstep((x+.257)/.514)
 for bone in ['Thigh','Shin','Foot']:
  a=BONES.index(bone+'.L');b=BONES.index(bone+'.R')
  total=w[:,a]+w[:,b]
  mix=.37+.47*fall
  w[:,a]=(1-mix)*w[:,a]+mix*total*left;w[:,b]=total-w[:,a]
 g,f=refine(np.column_stack([p,c,w]),f,.303)
 p,c,w=g[:,:3],g[:,3:6],g[:,6:]
 z=c[:,2];uv=c[:,[0,2]]
 stops=[hem,hem+.022,hem+.036,hem+.043,1.021,1.032,1.078]
 for k,ma in enumerate(['pants','piping','pants','cloth' if not full else 'pants','piping','sash']):
  extract(geo,p,w,f,z,ma,uv,lo=stops[k],hi=stops[k+1])
def tailor(geo,v,sk,info):
 woman=info['sex']=='female';s=info['height']/H;swim=info['kind']=='bather'
 if woman:skirt(geo,v,sk,info)
 if not swim:
  # Boot soles and uppers
  for k,sn in enumerate(['.L','.R']):
   o=sk[BONES.index('Foot'+sn),0]
   axis=Rot.from_euler('z',.046 if k==0 else -.046).as_matrix()
   geo.rings([(z*s,x*s,y*s,0,-.066*s) for z,x,y in [(.001,.053,.141),(.022,.057,.146),(.028,.054,.144),(.051,.055,.143),(.066,.051,.119),(.084,.047,.085)]],'Foot'+sn,'shoes',24,axis=axis,origin=(o[0],o[1],0))
  sh=sk[4,0];z=sh[2];cy=sh[1]
  geo.rings([(z+u*s,r*s,r*.914*s,0,cy-.005) for u,r in [(-.074,.093),(-.031,.085),(.024,.076),(.026,.067)]],'Chest','shirt')
  if not woman:
   # tie, button front and coat lapels interpolated over the chest
   for side in [-1,1]:
    geo.ellipsoid((.031*side,cy-.099*s,z-.028*s),(.029*s,.015*s,.019*s),'Chest','sash',11,7,Rot.from_euler('y',-.14*side).as_matrix())
   geo.ellipsoid((0,cy-.103*s,z-.028*s),(.017*s,.019*s,.017*s),'Chest','sash',11,7)
  else:
   geo.ellipsoid((0,cy-.091*s,z-.019*s),(.021,.012,.026),'Chest','button',13,8)
  surf,wwt,pat=geo.tail
  from scipy.interpolate import LinearNDInterpolator
  interp=LinearNDInterpolator(pat[:,[0,2]],np.column_stack((surf,wwt)))
  lookup=cKDTree(pat[:,[0,2]])
  def front(x,z,ofs=.003):
   cost=interp([[x,z]])[0]
   if not np.isfinite(cost[0]):cost=np.r_[surf[lookup.query([x,z])[1]],wwt[lookup.query([x,z])[1]]]
   cost[1]-=ofs*s
   return cost[:3],cost[3:]
  for j in range(7):
   zf=1.377-j*.048
   pt,wt=front(0,zf,.002)
   geo.ellipsoid(pt,(.0073,.005,.0073),wt,'button',9,5)
  n=int(info['name'][-2:])
  if woman:
   # High neckline, cameo, braid and a short lace yoke.
   for sign in [-1,1]:
    org=front(.014*sign,1.412,.008)[0]
    if n%3!=0:geo.ellipsoid(org,(.032,.014,.018),'Chest','ribbon',12,7,Rot.from_euler('y',-.52*sign).as_matrix())
   org,wt=front(0.,1.414,.019)
   geo.ellipsoid(org,(.014,.012,.018),wt,'button',12,7)
   for off,rad,mat in [(0.,.0068,'shirt'),(-.017,.0038,'sash'),(.023,.00286,'piping')]:
    pp=[];ww=[]
    for x0 in np.linspace(-.161,.161,45):
     zz=1.296+abs(x0)*.538+off+.003*cos(164*x0)
     pt,wt=front(x0,zz,.008)
     pp.append(pt);ww.append(wt)
    geo.tube(pp,rad,np.asarray(ww),mat,6)
   if n%3==0:
    for a0 in np.linspace(-1,1,13):
     pt,wt=front(.101*a0,1.389+.04*a0**2,.014)
     geo.ellipsoid(pt,(.0067,.005,.0068),wt,'button',8,5)
  if info['coat']:
   for sign in [-1,1]:
    vv=[];ww=[];ff=[]
    for j in range(22):
     t=j/21
     zi=1.075+.372*t
     off=(zi-1.089)*.23-.001
     width=.009+.054*t*(1.227 if t<.815 else .758)
     for a in [off,off+width*.5,off+width]:
      pt,wt=front(sign*a,zi,.004+.003*(a-off)/width)
      vv.append(pt);ww.append(wt)
     if j:
      for u in [0,1]:
       i=3*j+u;ff.append((i-3,i-2,i+1,i))
    geo.add(vv,ff,np.array(ww),'lapel')
    geo.tube(vv[2::3],.00189,np.asarray(ww[2::3]),'lapel',5)
   # Slanted breast welt with pocket square. A fine brass watch chain just above the waist seam.
   vv=[];ww=[];ff=[]
   for i,xf in enumerate(np.linspace(.079,.143,12)):
    zh=1.276+.161*(xf-.076)
    for tx in [zh-.012,zh+.001]:
     p1,w1=front(xf,tx,.0058);vv.append(p1);ww.append(w1)
    if i:ff.append((2*i-2,2*i-1,2*i+1,2*i))
   geo.add(vv,ff,np.asarray(ww),'lapel')
   if n%3!=1:
    ss=np.array([front(x,z,.0081)[0] for x,z in [(.084,1.277),(.136,1.285),(.124,1.308),(.107,1.314)]])
    geo.add(ss,[[0,1,2,3]],'Chest','shirt')
   pp=[];ww=[]
   for q in np.linspace(.002,1.,28):
    p1,w1=front(q*.137,1.112-.078*sin(pi*q)-.032*q,.012)
    pp.append(p1);ww.append(w1)
   geo.tube(pp,.00246,np.asarray(ww),'button',6)
   hip=sk[0,0]
   # Coat skirts with a narrow opening below the last button.
   u=v[:13380];a=u[(abs(u[:,2]-hip[2])<.068)&(abs(u[:,0])<.235)]
   rx=max(a[:,0])+.023;ry=(a[:,1].max()-a[:,1].min())/2+.026
   cy=.5*(a[:,1].min()+a[:,1].max())
   def flex(j,t,p):
    amp=[.52,.51,.33,.149,.02,0][j]
    l=smoothstep((p[:,0]+.087)/.174)
    return (1-amp)*mat_v('Pelvis')[None]+amp*(l[:,None]*mat_v('Thigh.L')[None]+(1-l)[:,None]*mat_v('Thigh.R')[None])
   geo.rings([(hip[2]+s*z0,rx*am,ry*am,0,cy) for z0,am in [(-.136,1.08),(-.131,1.084),(-.056,1.048),(.021,1.037),(.084,.982),(.126,.778)]],flex,'cloth',36)
def headwear(geo,v,sk,info):
 s=info['height']/H;head=sk[5,1]
 h=info['height'];cx=0;cy=head[1]-.011
 origin=np.array([cx,cy,h]);female=info['sex']=='female';swim=info['kind']=='bather'
 style=info['hat']
 num=int(info['name'][-2:])
 mirror=1 if num%3 else -1
 hatpitch=([.041,-.117,.067,-.058,.156,-.085,.043,-.061,.051,.035,-.097,.129][num%12] if female and not swim else (.0 if swim else .019*cos(num)))
 sweep=([-.02,.07,.035,.045,.112,.039,.081,-.066,.018,.076,-.029,.111][num%12] if female and not swim else .042)
 def turn(p):
  return origin+s*(Rot.from_euler('xy',[sweep,hatpitch]).as_matrix()@np.array(p))
 def rings(rs,m='hat',res=40,flute=None,bangle=0.):
  a=Rot.from_euler('xy',[sweep,bangle+hatpitch]).as_matrix()
  geo.rings([(s*z,s*rx,s*ry,0,0) for z,rx,ry in rs],'Head',m,res,axis=a,origin=origin,flute=flute)
 if style=='bonnet' or style=='cap':
  def ft(j,a):return 1+(.024 if j<=2 else .074)*np.cos(17*a+j*.17)
  rings([(-.091,.079,.099),(-.078,.094,.11),(-.059,.098,.117),(-.03,.104,.127),(.019,.097,.115),(.039,.07,.096),(.064,.034,.049),(.064,.0001,.0002)],'hat',48,ft)
  rings([(-.082,.081,.106),(-.067,.092,.113),(-.052,.098,.116)],'ribbon')
  for j in [0,1]:
   geo.ellipsoid(origin+s*np.array([-.094,.025,-.054+(.031*j)]),(.033,.046,.021),'Head','ribbon',12,7)
 elif style=='straw' or style=='broad':
  r=([.196,.177,.181,.212,.174,.198,.201,.226,.178,.188,.201,.175][num%12] if female else .151+.009*cos(num))
  lift=([.02,.013,.022,-.006,.021,.047,-.006,.026,.009,.041,.026,.008][num%12] if female else -.0012)
  lip=[.0,.014,.004,.011,.024,-.002,.026,.018,.006,.012,-.005,.018][num%12] if female else .003
  rings([(-.073,.073,.094),(-.069,r*.84,r*.878),(-.073+lip,r,r*1.067),(-.064+lip,r,r*1.064),(-.059,r*.84,r*.878),(-.054,.107,.125),(-.023,.101,.121),(.027+lift,.096,.117),(.039+lift,.092,.113),(.039+lift,.001,.001)])
  rings([(-.056,.108,.13),(-.049,.109,.131),(-.014,.106,.124),(-.01,.101,.123)],'ribbon')
  rings([(-.068+lip,r+.0014,r*1.067),(-.064+lip,r+.0014,r*1.066),(-.062+lip,r,r*1.064)],'ribbon')
  if female:
   # Silk rosettes and bent feather vanes, arranged differently on each hat.
   shift=(num%4)*.191
   for j in range(4+num%3):
    q=.431+shift+.21*j
    org=turn([.125*sin(q)*mirror,-.137*cos(q),-.019+.017*math.cos(j*3.22)])
    col='ribbon' if (j+num)%2 else 'piping'
    if num%4==0 and j<2:col='shirt'
    for v0 in range(5):
     a0=v0*1.256
     pt=org+.015*np.array([cos(a0),sin(a0)*.37,sin(a0)])
     geo.ellipsoid(pt,(.018,.0095,.012),'Head',col,8,5,Rot.from_euler('y',-a0).as_matrix())
    geo.ellipsoid(org+np.array([.002,-.011,.002]),(.01,.012,.01),'Head','button',8,5)
   nfeather=[2,0,1,3,2,1,0,3,2,1,0,2][num%12]
   for j in range(nfeather):
    a0=np.linspace(0,1,21);h=(.171+(.047 if num%4==3 else 0))*(1.-j*.192)
    dr=.081+.018*j
    vv=[turn([mirror*(.101+dr*t+.018*sin(t*3)),.027-.125*t*(1.-t)+.091*t*t+j*.017,-.036+h*t-.046*t**5]) for t in a0]
    geo.tube(vv,.00182,'Head','ribbon',5)
    for g in [1,-1]:
     vs=[];fs=[]
     for i,t in enumerate(a0):
      k=sin(pi*(t**.882))**.64
      for rank in [0.,.44,1.]:
       tt=rank*k*g
       vs.append(vv[i]+np.array([-.0091*tt*mirror,-.0183*tt+.005*sin(27*t)*k,.016*abs(tt)]))
      if i:
       for l in range(2):
        m=i*3+l;fs.append((m-3,m-2,m+1,m))
     geo.add(vs,fs,'Head','ribbon' if j%2==0 else 'piping')
 elif style=='bowler':
  rings([(-.079,.069,.089),(-.066,.124,.144),(-.044,.152,.166),(-.034,.147,.166),(-.054,.107,.12),(.004,.107,.124),(.035,.098,.116),(.054,.082,.094),(.069,.056,.067),(.072,.001,.002)])
  rings([(-.056,.11,.128),(-.029,.111,.129)],'ribbon')
 elif style=='silk':
  rings([(-.069,.096,.118),(-.061,.157,.177),(-.05,.158,.177),(-.047,.111,.132),(.037,.094,.121),(.115,.113,.14),(.128,.109,.133),(.13,.001,.001)])
  rings([(-.046,.114,.134),(-.017,.109,.132)],'ribbon')
 if female and style not in ['bonnet','cap']:
  # Twisted knot at the nape, with a dark ribbon.
  org=origin+s*np.array([0,.095,-.093])
  geo.ellipsoid(org,(.072,.063,.066),'Head','hairbase',20,11)
  for j in range(8):
   a=np.linspace(0,2*pi,32)
   pts=[org+s*np.array([.069*cos(t),.053*sin(t),-.031+.008*j+.016*cos(t+j*.11)]) for t in a]
   geo.tube(pts,.006,'Head','hairbase',5)
def moustache(geo,v,sk):
 # Victorian moustaches on selected male spectators.
 e=(v[:13380,2].max()-sk[5,0,2])/.185
 center=sk[5,0,2]+.018*e
 face=v[:13380]
 for sn in [-1,1]:
  zz=[];yy=[]
  for i in range(9):
   x=(.002+.0057*i)*sn*e
   q=face[(np.abs(face[:,0]-x)<.011)&(np.abs(face[:,2]-center)<.014)]
   if not len(q):continue
   cy=q[:,1].min()-.002*e
   z=center+(.004*sin(i/3)-.0016*i)*e
   geo.ellipsoid((x,cy,z),(.0083,.0076,(.0135-.001*i)*e),'Head','hairbase',9,6,Rot.from_euler('y',sn*.85).as_matrix())
def faceshape(v,seed,age):
 r=random.Random(9312+seed)
 def rand(a,b):
  return r.uniform(a,b)
 def val(k,amount):
  if amount!=0:v[:]+=abs(amount)*target(k+('-incr' if amount>0 else '-decr'))
 def move(k,amount):
  if amount!=0:v[:]+=abs(amount)*target(k+('-up' if amount>0 else '-down'))
 v+=rand(.09,.37)*target('head-'+r.choice(['rectangular','triangular','round','square','diamond','oval']))
 v+=age*.33*target('head-age-incr')
 v+=rand(.03,.216)*target('head-fat-incr')
 move('mouth-angles',rand(.04,.475))
 v+=rand(.03,.27)*target('mouth-dimples-in')
 v+=rand(.03,.25)*target('mouth-laugh-lines-in')
 move('eyebrows-angle',rand(-.206,.228))
 move('eyebrows-trans',rand(-.264,.255))
 for k,a in [('chin-height',.209),('chin-width',.352),('mouth-scale-horiz',.226),('nose-scale-horiz',.28),('nose-volume',.19),('nose-scale-depth',.253),('mouth-upperlip-height',.18),('mouth-lowerlip-height',.188),('chin-prominent',.238)]:
  val(k,rand(-a,a))
 for k in ['cheek-bones','cheek-volume']:
  s=rand(-.26,.307)
  val('l-'+k,s);val('r-'+k,s)
 return v
def fingers(v,bathing,index):
 joints=bone_ends(v)
 move=np.zeros_like(v)
 for side,s in [('.L',1),('.R',-1)]:
  def jnt(i,num=1):return joints['finger%d-%d'%(i,num)+side]
  base=jnt(3)[0]
  axis=unit(jnt(2)[0]-jnt(5)[0])
  along=unit(jnt(3,3)[1]-jnt(3)[0])
  sign=-np.sign(np.cross(axis,along)[0])*s
  around=unit(np.cross(axis,along))
  for finger in [1,2,3,4,5]:
   R=np.eye(3);ofs=np.zeros(3)
   for num in [1,2,3]:
    a,b=jnt(finger,num)
    # Curl and soften the fan of the four fingers. Bathers stretch their hands.
    amp=(.355 if index%3!=1 else .569) if bathing else .844
    curl=([.0,.059,.15,.112][num]+(finger-2)*.041)*sign*amp
    if finger==1:
     mu=Rot.from_rotvec(around*.11*s if num==1 else axis*.128*sign).as_matrix()
    else:
     fan=-np.arcsin(unit(b-a)@axis)*.561 if num==1 else 0
     mu=Rot.from_rotvec(axis*curl).as_matrix()@Rot.from_rotvec(-around*fan).as_matrix()
    after=R@mu
    ofs+=(R-after)@a;R=after
    ii,ww=np.array(wfile['finger%d-%d'%(finger,num)+side]).T;ii=ii.astype('i')
    move[ii]+=((v[ii]@R.T+ofs)-v[ii])*ww[:,None]
 return v+move
def make(request):
 kind,sex,i=request
 woman=sex=='female';bathing=kind=='bather'
 key=kind[0]+sex[0]+('%02d'%i)
 r=random.Random(4537+298*i+17*woman+98*bathing)
 race=i%12
 if race in (4,10):a=[.15,.817,.033];skin='asian'
 elif race in (7,):a=[.092,.034,.874];skin='african'
 elif race in (9,11):a=[.59,.161,.249];skin='caucasian'
 else:
  af=r.uniform(0,.09);as_=r.uniform(.0,.209)
  a=[1.-af-as_,as_,af];skin='caucasian'
 age=r.uniform(.0,.23) if i%5!=2 else r.uniform(.36,.741)
 height=r.uniform(1.617,1.751) if woman else r.uniform(1.676,1.885)
 muscle=r.uniform(-.14,.37) if woman else r.uniform(.098,.67)
 body=r.uniform(-.283,.348) if bathing else r.uniform(-.214,.532)
 if i%6==0 and not woman:muscle=.68;body=.119
 hair=r.choice(['short01','short02','short04']) if not woman else r.choice(['short01','short01','short02'])
 if skin=='african':hair='afro01' if i%2 else 'short01'
 hat='none' if not woman else r.choice(['cap','none','bonnet','none'])
 if not bathing:hat=r.choice(['broad','straw','broad']) if woman else r.choice(['bowler','straw','straw','bowler','silk','none'])
 meta=dict(name=key,kind=kind,sex=sex,skin=skin,age=age,height=height,mass=body,hat=hat,hair=hair,coat=(not woman) and (i%5!=1),piping=(i%4!=2),hem=r.uniform(.57,.648) if woman else r.uniform(.68,.764),stockings=woman and i%4!=2,logo=bathing and not woman and i%4!=3)
 sv=faceshape(morph(sex,a,age,muscle,body),i+(11 if bathing else 0)+19*woman,age)
 mag=height/np.ptp(sv[:13380,1]);bottom=sv[:13380,1].min()
 def fit(x):
  u=zup(x*mag)
  u[:,2]-=bottom*mag
  return u
 v=fit(sv);sk=skeleton(v);v=fingers(v,bathing,i)
 geo=Figure()
 skin_fn=globals()['skin']
 skin_fn(geo,v,sk,meta)
 body_accessory(geo,sv,fit,'eyes/low-poly','eye')
 lip=bone_ends(v)['oris05'][1]
 u=height/H
 geo.ellipsoid(lip+np.array([0,.022,-.006])*u,(.019*u,.004*u,.011*u),'Head','mouth',16,7)
 geo.ellipsoid(lip+np.array([0,.0145,-.0026])*u,(.014*u,.0036*u,.00345*u),'Head','teeth',16,6)
 body_accessory(geo,sv,fit,'eyebrows/eyebrow001','brow')
 if hat not in ('bonnet','cap'):body_accessory(geo,sv,fit,'hair/'+hair,'hair')
 else:
  # Smooth wet hair under cap
  geo.ellipsoid((0,sk[5,1,1]+.006,height-.076),(.087,.101,.088),'Head','hairbase',20,12)
 uniform_shape(geo,v,sk,meta)
 tailor(geo,v,sk,meta)
 headwear(geo,v,sk,meta)
 if not woman and not bathing and i%3==0:moustache(geo,v,sk)
 return geo.save(key,sk,meta)
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 count=int(sys.argv[1]) if len(sys.argv)>1 else 6
 jobs=[(k,s,i) for k in ['bather','spectator'] for s in ['male','female'] for i in range(count)]
 with ProcessPoolExecutor(6) as pool:
  for r in pool.map(make,jobs):print(r,flush=True)
