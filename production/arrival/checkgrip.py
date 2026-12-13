"""Physical clearance of the ten rail facets across fractional shutters."""
import sys
sys.dont_write_bytecode=True
from stage import out,np,_norm
from clearance import separate,ORIGIN
from brace import classes,body,hands

def run():
 d=np.load(out/'gripcheck.npz')
 t=d['t'];h=hands(body(601),9);ix=d['ids'];classes_=np.zeros(len(body(601).data['v']),int)
 classes_[h.ids]=classes(h)
 labels=classes_[ix][t].max(1)
 r=[]
 for f,v in zip(d['f'],d['v']):
  q=(v-ORIGIN)*1.e3
  sep,n=separate(q[t,1:])
  r.append([f,*[sep[labels==j].min() for j in range(6)]])
 r=np.array(r)
 for name,sel in (('lowering',r[:,0]<182.),('planted',(r[:,0]>=182.)&(r[:,0]<=199.5)),('lift',(r[:,0]>199.5)&(r[:,0]<204.)),('clear',r[:,0]>=204.)):
  a=r[sel]
  print(name,'samples',len(a),'palm thumb index middle ring little, mm',a[:,1:].min(0).round(4),'at',a[a[:,1:].argmin(0),0],flush=True)
 assert r[:,1:].min()>.07
 planted=r[(r[:,0]>=182.)&(r[:,0]<=199.5)]
 assert planted[:,2:].max()<.5
 print('Contact variation through hold',np.ptp(planted[:,1:],axis=0).round(5),'mm')
 print('Minimum gap',r[:,1:].min(),'mm')
 np.savetxt(out/'grip.dat',r)
if __name__=='__main__':run()
