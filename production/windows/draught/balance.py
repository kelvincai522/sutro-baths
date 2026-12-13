from survey import *
sys.path.insert(0,str(D.parent))
from plumb import *
def rewrite():
 file=D.parent/'strath.py'
 text=file.read_text().replace('from outcrop import *','from outcrop import *\nimport plumb')
 original=' target=V((sin(yaw)'
 assert original in text
 text=text.replace(original,''' dx,dy,dz,ay,ap,ar=plumb.sample(f)
 p+=V((dx,dy,dz))
 yaw+=ay;pitch+=ap;roll+=ar
 target=V((sin(yaw)''')
 (D.parent/'airtrack.py').write_text(text)
if __name__=='__main__':
 X=np.stack([sample(i) for i in range(1,289)])
 print('max 3d offset mm',round(1e3*np.linalg.norm(X[:,:3],axis=1).max(),3))
 for k in (0,1,2):
  a=np.diff(X,n=k,axis=0)*(24.**k)
  a[:,:3]*=1000.;a[:,3:]=np.degrees(a[:,3:])
  print(k,'RMS mm and degrees',np.sqrt((a**2).mean(0)).round(4),'max',abs(a).max(0).round(4))
 # Compare camera-space maximum deviation to a cubic fit over 36 frames.
 all=[]
 for f in range(1,254):
  x=np.arange(36);samples=[]
  for i in x:
   p,r,l=camera(i+f)
   ax,ay,az,bx,by,bz=sample(i+f)
   dr=r@np.array([ax,ay,az])/58.
   samples.append([l*(bx+dr[0]),l*(by+dr[1])])
  pts=np.asarray(samples)
  basis=np.vander(x/17.5-1.,4)
  residual=pts-basis@np.linalg.lstsq(basis,pts,rcond=None)[0]
  rms=np.sqrt(np.sum(residual**2,axis=1).mean());all.append(rms)
  if f in (1,86,138,244):print('36 frames',f,'rms',round(rms,3),'max',abs(residual).max().round(3))
 print('Range',np.percentile(all,[0,10,25,50,75,90,100]).round(3))
 rewrite()
