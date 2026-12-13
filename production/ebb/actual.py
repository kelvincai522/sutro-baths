from lookpose import *
from ebb import *
from ebbmetrics import speed,angular
class Motion:
 def __init__(self,n,new=True):
  self.n=n
  self.a=Data(n)
  self.folder='revised' if new else 'original'
  self.d=np.load(TMP/self.folder/f'{n}.npz')
  self.f=self.d['f']
  self.v=np.load(TMP/self.folder/f'{n}-p.npy',mmap_mode='r')
  self.p=self.d['j'];self.r=self.d['m']
 def at(self,ts):
  indices=np.searchsorted(self.f,ts)
  assert np.array_equal(ts,self.f[indices])
  return indices
 def bone(self,k):return self.p[:,k],self.r[:,k]
 def sheet(self,ts,view='cam',scale=1.7,mode=4,wh=(460,300),out='actual',ncol=3,center=3):
  rows=[]
  for i in self.at(ts):
   rows.append(panel(self.a,self.f[i],self.n,self.p[i],self.r[i],v=self.v[i],view=view,scale=scale,mode=mode,wh=wh,at=center))
  sheet(rows,ncol,f'{out}-{self.n}-{self.folder}')
def model_hand(d,n,f,j,p,r,s):
 a=d.a
 return None
def actual_frame(d,t,xy,wh,mode=4):
 k=d.at(t)
 v=d.v[k]
 uv=d.a.projected(v[None],np.array([t]),mode==4)[0]
 uv[:,:2]-=xy
 c=d.a['camera'][int((t-.5)*4),:3,3]-d.p[k,3]
 w,h=wh
 im=np.full((h,w,3),[122,116,42],'B')
 if mode!=4:im=np.full((h,w,3),[34,48,63],'B')
 im,depth=draw(v,uv,c,h,w,mode=mode,faces=d.a.tri,colors=d.a.mat,im=im)
 return im,depth
def show(ts,out,subjects=IDS,cols=3,mode=4,scale=1.6,wh=(395,245),center=3,new=True):
 movies={n:Motion(n,new) for n in subjects}
 im=[]
 for n,d in movies.items():
  a=d.a
  for k in d.at(ts):
   t=d.f[k];p=d.p[k];r=d.r[k]
   v=d.v[k]
   im.append(panel(a,t,n,p,r,v=v,view='cam',scale=scale,mode=mode,wh=wh,at=center))
 sheet(im,cols,out)
def paired(ts,out='paired',actors=IDS,scale=1.35,mode=4,wh=(414,254),cols=1):
 old={n:Motion(n,False) for n in actors}
 new={n:Motion(n,True) for n in actors}
 im=[]
 for t in ts:
  for n in actors:
   for data in (old,new):
    d=data[n];k=d.at(t)
    im.append(panel(d.a,t,n,d.p[k],d.r[k],v=d.v[k],view='cam',scale=scale,mode=mode,wh=wh))
 sheet(im,cols,out)
if __name__=='__main__':
 show([1.,13.,29.,41.,51.,59.],'actual',cols=3,mode=4)
