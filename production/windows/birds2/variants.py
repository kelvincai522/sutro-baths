from anatomy import *
from preview import *
from scipy.spatial.transform import Rotation
from exposure import exposure
part=w.STROKES;steer=w.STEER;cup=w.CUP
def variant(j):
 w.STROKES=part;w.STEER=steer;w.CUP=cup
 if j==0:return
 w.STEER=steer[:1]+(steer[1][:3]+((113.2,10.1,.584),(130.,10.4,-.143),(151.8,13.2,.483))+steer[1][-2:],)+steer[2:]
 if j==1:return
 w.CUP=cup[:1]+(cup[1][:4]+((114.6,4.6,.736),(123.8,4.4,-.825),(132.4,3.9,.752))+cup[1][-2:],)+cup[2:]
 f=(130.9,130.9,142.5,124.2,136.5,127.95)[j]
 if j==3:
  phrase=((f,(7.61,7.88),(.696,.601)),(147.5,(7.33,7.13,7.24,7.55),(.75,.91,.94,.79)))
 elif j==5:
  phrase=((f,(7.71,7.39,7.62),(.62,.91,.73)),(158.7,(7.61,7.64),(.85,.71)))
 else:
  phrase=((f,*part[1][3][1:]),)
 w.STROKES=part[:1]+(part[1][:3]+phrase+part[1][4:],)+part[2:]
class Trial(Scene):
 def apply(self,i,s):
  self.i=i;self.s=s;shape=self.mesh[i]['rest'].astype('d')
  count=len(shape);n=len(wing()[0])
  head=slice(0,1168);tail=slice(count-2*n-216,count-2*n)
  controls=list(w.body_shapes(shape,head,tail,s))
  for sign in [-1,1]:
   v,tri,tags,b=wing(i,sign)
   x=count-2*n if sign<0 else count-n
   section=slice(x,x+n);assert np.max(abs(shape[section]-v))<.00001
   for name,delta,val in w.wing_shapes(v,tags,s,sign):controls.append((section,name,delta,val))
  masses=[];coef=[]
  for section,name,d,v in controls:
   a=np.zeros_like(shape);a[section]+=d;masses.append(a.ravel());coef.append(v)
  self.basis=np.array(masses)
  self.vals=np.column_stack(coef)
  self.shape=shape
 def raw(self,f):
  i=self.i
  base=super().raw(f).copy()
  j=(f+1.)*8;j0=int(j);u=j-j0
  def sample(z):return (1.-u)*z[j0]+u*z[j0+1]
  v=self.shape+(sample(self.vals)@self.basis).reshape((-1,3))
  m=np.eye(4)
  X,Y,Z=sample(self.s.angles)
  m[:3,:3]=self.s.scale*Rotation.from_euler('yxz',[Y,X,Z]).as_matrix()
  m[:3,3]=sample(self.s.xyz)
  I=(3,4,0,1,2)[i]
  base['model%d'%I]=m
  base['body%d'%I]=v
  return base
if __name__=='__main__':
 sc=Trial('westwind');i=1
 frames=list(range(111,137,2))
 W,H=292,125
 result=Image.new('RGB',(6*W,len(frames)*H),(38,47,58));d=ImageDraw.Draw(result)
 for j in range(6):
  variant(j)
  s=w.track(i)
  sc.apply(i,s)
  print(j,s.air.min(),s.air.max(),np.degrees(s.bank.min()),np.degrees(s.bank.max()))
  for k,f in enumerate(frames):
   if f>=0:
    sample=exposure(sc,i,f,W-1,H-1,aa=1,steps=7,zoom=1.86)
   else:sample=sc.frame(i,f,w=W-1,h=H-1,zoom=1.86,aa=2)
   result.paste(pict(sample),(j*W,k*H))
   d.text((j*W+3,k*H+3),'%d / %03d'%(j,f),(35,52,74))
 result.save('choices.png')
