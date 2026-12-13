from step import *
from gesture import strain
def gaps(h,f,v):
 t,y,z=h.q.T
 if (h.j==12 and f>=1038.) or (h.j==19 and f>=1052.):
  floor=B.BOARD
 else:
  floor=B.DECK[626][int(h.j==19)]
  if h.j==19:floor=np.where(v[:,0]>=35.463379,1.230504,floor)
  if h.j==12:floor=np.where(v[:,0]>=35.771004,1.231438,floor)
 return (v[:,2]-floor)*1000.
def area(v,tri,gap,tolerance):
 a,b,c=np.sort(gap[tri],axis=1).T
 u,w,x=np.moveaxis(v[tri],1,0)
 face=np.abs(np.cross(w-u,x-u)[:,2])*500000.
 q=np.clip(tolerance,a,c)
 r0=((q-a)/np.maximum(1.e-6,b-a))*((q-a)/np.maximum(1.e-6,c-a))
 r1=((c-q)/np.maximum(1.e-6,c-b))*((c-q)/np.maximum(1.e-6,c-a))
 cover=np.where(tolerance<=a,0.,np.where(tolerance>=c,1.,np.where(tolerance<b,r0,1.-r1)))
 return np.sum(cover*face)
def summarize(h,poses,name,fs=None,detail=False,hit=True):
 t,y,z=h.q.T
 heel=(t<32.);ball=(t>80.)&(t<140.);toe=(t>=140.)
 trials=[heel,ball,*h.toes]
 test=time[(time>=1020.)&(time<=1148.)]
 rows=[];intersect=defaultdict(list);moves=[];contacts_by=defaultdict(list)
 for f in test:
  i=I(f);v=poses[i];gap=gaps(h,f,v)
  cells=np.array([gap[q].min() for q in trials]);use=gap<.2
  info=[f,gap.min(),use.sum(),area(v,h.tri,gap,.2),area(v,h.tri,gap,1.),*cells]
  rows.append(info)
  if hit:
   for key in ['board','deck','nails','fittings','rails']:
    n=contacts(v[h.tri],prop(key).mesh)
    if n:intersect[key].append((float(f),n))
  if fs is not None and f in fs:
   output='%7.2f %7.3f %3d %6.1f %6.1f '%tuple(info[:5])
   output+=' '.join('%5.1f'%x for x in cells)
   print(output)
  if i and np.any(use):
   d=(v-poses[i-1])*1000.
   contact=use & (gaps(h,f-.25,poses[i-1])<.2)
   if contact.any():moves.append([f,length(d[contact,:2]).max()*4.,length(d[contact,:2]).mean()*4.])
  if detail:
   for k,sel in enumerate(trials):
    if np.any(gap[sel]<.3):contacts_by[k].append((float(f),np.sum(gap[sel]<.3)))
 data=np.array(rows)
 print(h.key,name,'min gap',np.round(data[:,1].min(),5),'max support',int(data[:,3].max()),'mm2')
 print('collisions',{k:cluster(v) for k,v in intersect.items()})
 if moves:
  moves=np.array(moves);print('max slip mm/f',np.round(moves[np.argmax(moves[:,1])],2),'mean max',np.round(moves[np.argmax(moves[:,2])],2))
 if detail:
  for k,notes in contacts_by.items():print(['heel','ball','big','2','3','4','5'][k],cluster(notes))
 return data
def openstep(a,hs,detail=True):
 for h in hs:
  print('====',h.key)
  fs=np.r_[np.arange(1028.,1032.1,1.),np.arange(1043.,1049.1,.5)] if h.j==12 else np.r_[1036.,1040.,np.arange(1042.,1047.1,.5)]
  strain(h,h.new)
  summarize(h,h.v,'v',fs,detail)
if __name__=='__main__':openstep(*candidates())
