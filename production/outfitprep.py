from cabinet import *
from locks2 import Detail,Scalp,norm,ramp,unit
from filigree import crew,Ornament
from oilskin import bonnet,tucks
import grooming3
import numpy as np
def comb(o,sc,n):
 # Wet hair follows the measured scalp and the silhouette of the original groom.
 loose=n==623
 rng=o.rng
 waves=(o.key=='bm07')
 front=(.638 if o.key in ('bf00','bm04') else .485 if o.key=='bm02' else .471 if waves else .531)
 for layer,(clumps,group,segments) in enumerate(((82,7,16),(44,6,13),(37,4,12))):
  if n==622 and layer in (0,2):continue
  roots=np.linspace(-1.06,1.06,clumps)
  start=rng.normal(0.,.003,len(roots))+roots
  u0=np.repeat(start,group)[:,None]
  count=u0.shape[0]
  u=u0+rng.normal(0.,.0156,(count,1));f=np.linspace(0.,1.,segments)[None,:]
  k=abs(u)
  h0=front-.527*ramp(k,.547,1.013)+.022*np.sin(16*u)+.043*np.cos(8.*u)
  h0+=np.repeat(rng.normal(0,.023,clumps),group)[:,None]+rng.normal(0,.021,(count,1))
  if layer==0:
   h1=rng.uniform(1.433,2.26,(count,1))
  elif layer==1:
   h0+=rng.uniform(.162,1.187,(count,1))
   h1=rng.uniform(2.074,2.91,(count,1))
  else:
   if o.key=='bf00':h0-=rng.uniform(.035,.18,(count,1))
   h1=h0+rng.uniform(.487,.849,(count,1))
  if waves:
   h0+=rng.uniform(.01,.89,(count,1)) if layer==0 else rng.uniform(.01,.362,(count,1))
   h1=h0+rng.uniform(.108,.282,(count,1))
  h=h0*(1.-f)+h1*f
  arc=np.sin(f*np.pi)
  ug=(u+.162*arc*np.tanh(3.*u+.76)-.037*arc+.0195*np.sin(10.01*f+17.*u)*arc)*(1.-.08*f)
  if loose:ug+=.046*np.sin(8.*f+13.46*u)*arc
  h+=.0137*arc*np.sin(14*f+21.2*u)
  if waves:
   rot=2.*np.pi*(f*rng.uniform(1.2,2.67,(count,1))+u*.262)
   ug+=.048*np.sin(rot)
   h+=.037*np.cos(rot)*arc
  uk=np.clip(ug,-1.21,1.21)
  away=(.041 if waves else .194)+arc*(rng.uniform(.473,2.068,(count,1))+.627*np.sin(10.*f))
  away+=rng.normal(.031,.156,(count,1))
  away-=.732*(1.-ramp(f,0.,.147))
  if waves:away+=.738*(1.+np.cos(rot))
  # Short fibres at the hairline sit just above skin, away from the scalp cards.
  blend=ramp(f,.013,.267)
  if waves:blend=np.maximum(.859,blend)
  if layer==1:blend=np.maximum(.794,blend)
  pts=sc.at(uk,h,offset=away,k=blend)
  weight=rng.uniform(.163,.49,(count,1))*(1.-.977*ramp(f,.48,1.))
  if waves: weight*=1.22
  if layer==2:weight*=.562
  o.strands(pts,.001*weight,rng.choice([0,1,2,3],count,p=[.31,.412,.218,.06]),n=3,flat=.741)
def build(n):
 rec=LOOK[n];crew[n]=rec
 a=Ornament(n);tucks(a)
 if n==622:bonnet(a)
 grooming3.eye(a)
 h=Detail(a.key,n*19)
 scale,dx=norm(h);sc=Scalp(h)
 comb(h,sc,n)
 h.wet(rate=.21 if a.female else .29,amount=1.053)
 h.verts=[q*scale+dx for q in h.verts]
 v=np.vstack(h.verts);f=np.vstack(h.faces)
 w=np.vstack(h.weights)
 m=np.array([a.idx(k) for k in ('locks0','locks1','locks2','locks3','liquid')])[np.concatenate(h.ids)]
 a.add(v,f,w,m)
 path='cuff'+str(n);info=a.save0(path)
 np.save(NEAR/(path+'.npy'),a.trim)
 return info
if __name__=='__main__':
 rec={n:build(n) for n in WINDOWS}
 (NEAR/'ribbon.json').write_text(json.dumps(rec,indent=1))
 print(sum(d['verts'] for d in rec.values()),sum(d['tris'] for d in rec.values()),'vertices and triangles')
