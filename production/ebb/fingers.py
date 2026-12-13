from lookpose import *
from ebb import PALM,digits,controls
from scipy.spatial import cKDTree
def examine(n=288):
 a=Data(n);im=[]
 for s,j in [(1,9),(-1,16)]:
  form=digits(a.v,a.sk,s)
  orig=(a.v-a.sk[j,0])@PALM[s]*.103/a.lenb[j]
  x,y,z=orig.T
  dx=np.linalg.norm(form,axis=2)
  thumb=(dx[0]>.012)&(x>.062)
  base=((x>.1)&(dx[0]<.001)&(a.w[:,j]>.88))
  print(n,s,'field sizes',(1000.*dx.max(1)).round(1),'affected',np.sum(dx>.0001,axis=1),'non-hand max',dx[:,a.w[:,j]<.01].max())
  for label,w in [('old',[0,0,0]),('soft',[.57,.56,.69]),('load',[.95,.97,.13]),('min',[1,1,1])]:
   v=(a.v+np.einsum('j,jik->ik',w,form)-a.sk[j,0])@PALM[s]
   hand=v[base]
   d,i=cKDTree(v[thumb]).query(hand)
   print(label,'thumb clearance',round(d.min()*1000.,2),'mm')
   cp=np.array([.087,-.018,.0])
   for view in ('top','side','down'):
    im.append(panel(a,1,n,None,None,v=v,view=view,mode=0,wh=(444,239),center=cp,scale=1660.,text=('L ' if s>0 else 'R ')+label))
 sheet(im,3,f'fingers{n}')
if __name__=='__main__':
 for n in IDS:examine(n)
