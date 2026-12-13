from plant import *
from weight import metrics,show
from swimcontact import distances
import balancing as D
def candidates():
 m=mesh(626);a=Actor(626);p=a.p
 p.points=m.base;p.weights=m.w
 ids,shift=D._balance(p)
 a.pose(p);a.attach(ids,shift)
 hs=[]
 for j in [12,19]:
  h=toes(part(m,j));h.new=h.local.copy()
  joint=set(h.ids)
  selected=np.array([int(n) in joint for n in ids])
  ix=np.searchsorted(h.ids,ids[selected])
  h.new[:,ix]+=shift[:,selected]@h.axis*1000.
  h.v=a.sequence(h)
  hs.append(h)
 return a,hs
if __name__=='__main__':
 a,hs=candidates()
 print('changes',len(a.displacements[0][0]))
 print('min slack',[(k,x.min()) for k,x in a.p.audit.items()])
 for h in hs:
  print('max new',length(h.new-h.local).max(),'max world delta',length(h.v-h.world).max()*1.e3)
 show(a)
 distances(a,lambda a,f:a.positions(f),'new')
