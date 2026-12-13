"""North chute. The closing cavity translates across the pool before it vents."""
from pathlib import Path
base=Path('wake79')
def patch(src,pairs,dst=None):
 s=(Path('footfall')/src).read_text()
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 (base/(src if dst is None else dst)).write_text(s)
patch('bounds.py',[
 ("'footfall'","'wake79'"),("'high'","'north'"),("'_high'","'_north'"),("272*.01981","488*.0146"),
 ('1-np.exp(-2.4*m0)','1-np.exp(-1.98*m0)'),
 ('impulse,.955','impulse,.951'),('impulse,.69*prev','impulse,.607*prev'),
 ('mass*.651+.41*ease(p[:,2],.018,.326)+.18*ease(np.linalg.norm(u,axis=1),1.27,4.7)',
  'mass*.57+.235*ease(p[:,2],.018,.326)+.175*ease(np.linalg.norm(u,axis=1),1.53,5.3)'),
 ('max_workers=3','max_workers=2'),('min(1983,int(val*(15670','min(2307,int(val*(13581'),
 ('np.clip(rng.lognormal(-6.105,.537,n),.00094,.00671)','np.clip(rng.lognormal(-6.224,.576,n),.00088,.00598)')])
patch('bubbles.py',[('329991','866971')])
patch('roll.py',[
 ('first=842','first=726'),("'high'","'north'"),('629144','595721'),
 ('b.n[:]=np.maximum(1,np.rint(b.n*rng.uniform(.52,1.03,len(b.n)))).astype(\'i\')','''# Peel drops predominantly off the low, fast sides of the bow.
 # Entrained air is comparatively dim immediately behind the back.
 def step(x,a,b):return jet.ease(x,a,b)
 k=len(b.n)
 x,y,z=b.origin.T
 u,v,w=b.velocity.T
 time=b.time*24.+1.
 kinetic=step(np.hypot(u,v),.413,4.31)
 firstbow=step(time,737.69,729.25)
 rip=step(np.abs(y),.111,.45)
 backwash=step(-u,.62,4.29)*step(x,2.08,.682)
 sides=step(np.abs(v),.66,3.85)*rip
 # Preserve measured velocities and lateral asymmetry. Thin the rear
 # and the highest, most scattered tips on the late splash.
 density=(.65+.47*sides+.187*kinetic+.124*firstbow-.38*backwash)
 b.n[:]=np.maximum(1,np.rint(b.n*density*rng.uniform(.57,1.02,k))).astype('i')
 b.life[:]*=rng.uniform(.931,1.165,k)
 b.velocity[:,2]*=1.-.097*backwash-.121*step(z,.56,1.47)'''),
 ('rng.uniform(.792,1.173,len(b.n))','rng.uniform(.673,1.074,k)'),
 ('rng.lognormal(-.107,.304','rng.lognormal(-.097,.281'),
 ('w=np.clip((p[:,2]+.003)/.069,0.,1.)','''w=np.clip((p[:,2]+.003)/.064,0.,1.)
  # Follow the moving rim backwards to pick out the clear portions
  # of the curtain adjacent to the neighbouring, aerated folds.
  x,y,z=p.T
  dx,dy,dz=u.T
  x0=x-.041*dx;y0=y-.04*dy;z0=z-.048*dz
  t=(f-726.)/24.
  A=np.sin(16.4*x0+13.53*y0+6.99*z0-13.9*t)
  B=np.cos(8.751*x0-14.768*y0+24.56*z0+9.32*t+.977*A)
  C=np.sin(31.8*x0+39.292*y0-16.197*z0-11.22*t+.98*B)
  gauze=step(.45*A+.484*B+.27*C,-.63,.78)
  edge=step(z,.018,.35)
  w*=1.-edge*(.041+.248*gauze)
  a*=1.-.27*gauze*edge
  a=np.clip(a,0.,1.)''')])
patch('rebound.py',[
 ("'high':(842,886)","'north':(726,773)"),
 ('Above the high board • pressure and spray','North water slide • seat and heels'),
 ('Hands first • ','The last bend • ')])
patch('verify.py',[
 ("d/'footfall'","d/'wake79'"),('from footfall import','from wake79 import'),
 ("'DAWN.blend'","'TOWER.blend'"),("• high","• north"),
 ('[841,842,843,845,852,856,861,870,883,886,887]','[725,726,727,728,731,734,735,742,750,756,768,773,774]'),
 ('842','726'),('886','773')])
patch('review',[('footfall','wake79')])
patch('finish',[('footfall','wake79'),('roll.py" high','roll.py" north'),('run/high/','run/north/')])
