from preview import *
from hold import skin
from tuck import fit
from press import contact
def fitting(l,q,timing=(145.,151.5,207.35,214.)):
 h,ids,d=fit(l.k)
 assert np.array_equal(h.reps[:len(l.h.reps)],l.h.reps)
 rate=fade(time,*timing)
 belt=fade(time,145.,149.4,207.9,214.)
 change=np.zeros_like(h.v)
 change[:,:len(l.h.reps)]=rate[:,None,None]*(q-l.h.v)
 change[:,ids]+=d*belt[:,None,None]
 return h,contact(h,change)
def gather(l,q):
 h,change=fitting(l,q)
 m=h.m;k=h.k
 table=skin(k)
 active=(time>=145.)&(time<=214.)
 seam=fade(time,145.,147.7,210.25,214.)
 delta=change[:,h.mapid]+seam[:,None,None]*(h.v[:,h.mapid]-m.v[:,h.ids])
 mask=np.max(np.abs(delta),axis=(0,2))>1.e-10
 global_ids=np.r_[h.ids[mask],table.bodyids].astype('i')
 global_change=np.concatenate([delta[:,mask],table.body],1)
 assert len(global_ids)==len(np.unique(global_ids))
 order=np.argsort(global_ids)
 payload=dict(bodyids=global_ids[order],body=cast(global_change[active][:,order],'f'),beadsids=table.beadsids,beads=cast(table.beads[active],'f'))
 for key in ['body','beads']:
  assert np.max(np.abs(payload[key][[0,-1]]))<1.e-10
  payload[key][[0,-1]]=0.
  print(k,key,payload[key].shape,'width',len(payload[key+'ids']),'max',round(float(length(payload[key]).max()),4),flush=True)
 np.savez(sw/('walk%d.npz'%k),**payload)
def trial(k,name):
 l,q,v=solve(k,name,details=.35,blur=.95)
 gather(l,q)
if __name__=='__main__':
 for k,name in zip(pair,sys.argv[1:] or ['flannel','linen']):
  trial(k,name)
