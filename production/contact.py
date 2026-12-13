from response import *
from scipy.spatial import cKDTree
def person(who):
 for s in ['sun','north','lookout','deck','planks']:
  people=json.loads((perf/(s+'.json')).read_text())['people']
  for i,m in enumerate(people):
   if m['seed']==who:return reload_pose(s,i)
def handcloud(b,i,stationary=False):
 d=np.load('geometry/people/'+b.key+'.npz')
 points=d['v'][d['w'][:,i]>143]-b.sk[i,0]
 if stationary:return points@b.corr[i].T
 return (points@trans(b.Q[:,i]))+b.loc(i)[:,None]
if __name__=='__main__':
 for who,seq in clap.items():
  b=person(who)
  left=handcloud(b,9,True)
  print(who,'physical hand extent',left.min(0).round(3),left.max(0).round(3))
  near=left[(left[:,2]<-.025)&(left[:,2]>-.083)]
  a,b0=np.linalg.eigh(np.cov(near.T)[:2,:2])
  print('thickness',(2*np.sqrt(a)).round(3),'normal',b0[:,0].round(3))
  L=handcloud(b,9);R=handcloud(b,16)
  metrics=[]
  for t in seq:
   j=np.argmin(abs(t-b.t))
   l=L[j];r=R[j]
   metrics.append([l[:,0].min()-r[:,0].max(),cKDTree(l).query(r,k=1)[0].min()])
  print('gaps',np.array(metrics).round(3).T)
  V=L[:,:,0].min(1)-R[:,:,0].max(1);tv=np.where((b.t>seq[0]-.711)&(b.t<seq[-1]+.783))[0]
  print('at',b.t[tv[np.argmin(V[tv])]],V[tv].min())
