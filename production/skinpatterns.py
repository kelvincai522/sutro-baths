"""Body-relative masks for sheen, veins and warmth. All attributes follow the existing armature."""
from neardeck import *
import numpy as np
def smooth(x):
 v=np.clip(x,0.,1.)
 return v*v*(3.-2.*v)
def build(key):
 q=np.load(G/'people'/(key+'.npz'))
 def points(k):return q['v'][np.unique(q['f'][q['mi']==list(q['materials']).index(k)])]
 v=q['v'].astype(float);sk=q['sk'];w=q['w']/255.
 meta=json.loads(str(q['meta']))
 x,y,z=v.T;pos=abs(x)
 t=z+meta['hip'][2]
 ez=points('eye')[:,2].mean()
 lip=points('mouth').mean(0)
 upper=w[:,7]+w[:,14];forearm=w[:,8]+w[:,15];hand=w[:,9]+w[:,16]
 addleg=w[:,10]+w[:,17];lower=w[:,11]+w[:,18];feet=w[:,12]+w[:,19]
 elbows=4.*upper*forearm
 knees=smooth(1.-abs(z-sk[11,0,2])/.117)*(addleg+lower)
 sides=np.minimum(1.,w[:,0]+w[:,1]+w[:,2]+w[:,3])
 lowerarms=forearm*smooth((sk[8,0,2]-z-.004)/.185)
 neck=w[:,4]
 cheeks=np.exp(-((pos-.057)/.022)**2-((z-ez+.042)/.024)**2-((y-lip[1]-.018)/.049)**2)
 face=w[:,5]*smooth((-.046-y)/.052)
 philtrum=np.exp(-((pos-.008)/.017)**2-((z-lip[2]-.018)/.013)**2)*face
 stubble=np.zeros_like(z)
 if key.startswith('bm'):
  nose=smooth((lip[2]+.026-z)/.034)
  jaw=smooth((pos-.008)/.036)*smooth((lip[2]+.036-z)/.035)
  lipline=np.exp(-((z-lip[2]-.003)/.009)**2)*np.exp(-((x)/.029)**4)
  stubble=(1.-.73*lipline)*np.maximum(nose,jaw)*np.minimum(1.,w[:,5]+w[:,4]*.4)*smooth((-y-.029)/.042)
  stubble*=[.8,.39,1.03,.71,.72,1.,.64,.98,.98,.52,.81,.93][int(key[-2:])]
 pink=hand*.136+elbows*.165+knees*.15+feet*.097+philtrum*.084+neck*.055+cheeks*.132
 brown=hand*.065+forearm*.178+upper*.069+elbows*.13+knees*.078+.051*neck+.136*face+.128*(lower+addleg)+feet*.159
 cool=stubble*.195
 # Broken sheen across sun-exposed skin, shins, wrists, folded fingers and temples.
 damp=np.clip(.281+.251*sides+.236*upper+.154*forearm-.18*hand+.193*face+.412*philtrum-.06*neck-.241*stubble+.152*lower+.201*feet-.041*knees+.17*cheeks,.071,.876)
 melanin=np.column_stack([1.-brown-.265*pink-1.49*cool,1.-brown-pink-.885*cool,1.-.859*brown-.715*pink-.44*cool])
 out=np.column_stack((damp,stubble,brown+pink))
 np.savez(NEAR/(key+'-map.npz'),color=np.float32(melanin),phys=np.float32(out))
 print(key,melanin.min().round(3),melanin.mean().round(3))
if __name__=='__main__':
 for key in set(r['key'] for r in named.values()):build(key)
