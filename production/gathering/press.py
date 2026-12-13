from hold import touched,palm
from garment import *
def contact(h,delta):
 # Initial contact pressure while the hand clears the starting position.
 k=h.k;m=touched(k)
 s=1 if k==497 else -1
 arm=palm(k,s)
 episodes={
  497:[(146.75,.0168,.043,(145.,146.64,146.75,149.05))],
  496:[(147.5,.0168,.036,(145.,147.3,147.42,149.6)),
       (149.5,.0048,.046,(146.8,148.74,149.65,151.8))]
 }
 from motion import fade
 from track import signed
 pressure=np.zeros_like(delta)
 for f,size,width,range0 in episodes[k]:
  i=I(f);q=h.v[i]+delta[i];hand=m.v[i,arm.ids]
  gap,p,idx=signed(q,h.tri,hand);r=np.argmin(gap)
  triangle=h.tri[idx[r]];tri=q[triangle]
  normal=unit(np.cross(tri[1]-tri[0],tri[2]-tri[0]))
  field=np.exp(-.5*(length(q-p[r])/width)**2)
  field[field<.002]=0.
  weight=fade(time,*range0)
  pressure-=normal*size*field[None,:,None]*weight[:,None,None]
 return delta+pressure
