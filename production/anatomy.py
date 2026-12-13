"""Individual shoulder, ribcage, jaw and profile shape corrections in bind space."""
from variety import *
import numpy as np
def smooth(x):
 x=np.clip(x,0.,1.)
 return x*x*(3.-2.*x)
def parameters(k):
 # Broad, fine, lean, and older body types. The same fit is used for costume seams and stray hairs.
 rng=np.random.default_rng(50331+431*k)
 j={443:-.66,548:.87,556:.15,557:-.34,558:.47,559:-.78,546:.89,549:-.42,579:.341,580:-.765,581:.09,582:.94,583:-.798,584:.423,625:.887,626:-.327,627:-.114,609:-.15,530:-.6,534:.57,545:.125,536:.84}.get(k,rng.uniform(-.86,.945))
 return [j,*rng.uniform(-1.,1.,11)]
def alter(k,q,v):
 info=json.loads(str(q['meta']))
 x,y,z=v.astype(float).T
 size=info['height']/1.745
 t=z/size;xx=x/size;yy=y/size
 s=np.abs(xx)
 w,aspect,muscle,profile,nose,width,eyes,line,asym,age,slope,weight=parameters(k)
 tags=list(q['materials'])
 def part(a):return q['v'][np.unique(q['f'][q['mi']==tags.index(a)])].mean(0)/size
 eye=part('eye');lip=part('mouth')
 l=yy+.032
 # Alter the soft part of the trunk and the edges of the upper arms, preserving limb lengths.
 trunk=smooth((.267-s)/.095)*smooth((.611-t)/.153)*smooth((t+.193)/.163)
 belt=np.exp(-((t-.116)/.173)**2)
 chest=np.exp(-((t-.383)/.154)**2)
 stomach=smooth((.164-s)/.154)*smooth(-yy/.070)*np.exp(-((t-.071)/.164)**2)
 s1=(.091*w+.057*aspect+.021)*trunk*chest+(.117*w+.017*weight+.027)*trunk*belt
 dx=xx*s1
 dy=yy*(.14*w+.086*chest*muscle+.078*w*belt)*trunk-(.033*w+.011)*stomach
 dz=-.008*age*chest*trunk*smooth((.067-yy)/.1)+slope*.015*xx*trunk
 # Four centimetres at the waist become a millimetre by the hip joint.
 zz=t-eye[2]
 head=smooth((zz+.206)/.085)*smooth((.16-s)/.05)
 jaw=np.exp(-((zz+.087)/.051)**2)
 ear=np.exp(-((zz+.037)/.056)**2-((s-.084)/.022)**2)
 temple=np.exp(-((zz+.01)/.043)**2)
 cheek=np.exp(-((zz+.041)/.027)**2-((s-.052)/.026)**2)*smooth((-yy-.041)/.045)
 chin=np.exp(-((zz+.103)/.027)**2-(s/.034)**2)
 crown=smooth((zz-.019)/.062)
 bridge=np.exp(-((zz+.026)/.026)**2-(s/.015)**2)*smooth((-yy-.116)/.019)
 eyebrow=np.exp(-((zz-.018)/.014)**2-((s-.036)/.035)**2)*smooth((-yy-.078)/.041)
 mouth=np.exp(-((t-lip[2])/.0146)**2-(s/.038)**2)*smooth((-yy-.076)/.042)
 dx+=head*(xx*(.041*aspect+.056*w+jaw*(.083*w+.056*width)+ear*.053*line+.039*eyes*temple)+.0026*asym*bridge+.002*age*jaw)
 dy+=head*(l*(.043*profile+.031*w)+.004*aspect*temple-.008*nose*bridge-.0059*width*chin-.0042*weight*eyebrow-.0045*muscle*cheek-.0027*line*mouth)
 dz+=head*(zz*(.041*age-.025*w)-.0059*width*chin-.0062*profile*jaw+.0064*line*crown+.029*asym*xx+.0032*line*bridge+mouth*(.046*xx*age+.127*abs(xx)*slope))
 # Avoid contact poses. Shoulder corrections end above the upper arm.
 if k==443:
  f=smooth((.205-s)/.071)
  dx*=f;dy*=f;dz*=f
 return (.043*np.tanh(np.column_stack((dx,dy,dz))/.043)*size).astype('f')

def prepare():
 data={**json.loads((NEAR/'extras.json').read_text()),**json.loads((NEAR/'sundry.json').read_text())}
 for key,rec in data.items():
  k=int(key);q=np.load(G/'people'/(rec['key']+'.npz'))
  a=np.load(NEAR/(rec['file']+'.npz'))
  stem=NEAR/('person%d.npz'%k)
  shape=alter(k,q,q['v'])
  trim=alter(k,q,a['v'])
  if k==556:shape+=np.load(NEAR/'rest556.npy')
  else:shape+=a['fit']
  assert np.max(abs(shape))<.074 and np.max(abs(trim))<.05
  np.savez(stem,shape=shape,trim=trim)
  print(k,np.max(abs(shape),axis=0).round(4),np.max(abs(trim),axis=0).round(4))
if __name__=='__main__':prepare()
