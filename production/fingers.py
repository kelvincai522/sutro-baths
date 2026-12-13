"""Fold the thumb beside the first metacarpal, bring the outer digits closer to the central finger."""
from gestures import *
def palm(b=role(556)):
 j=16
 src=np.load('geometry/people/'+b.key+'.npz')
 P=b.corr[j].T@fingerbasis(b,j)
 pos=(src['v']-b.sk[j,0])@P
 x,y,z=pos.T
 roll=ease(-y,.035,.063)*ease(x,.003,.063)*ease(src['w'][:,j].astype(float),18,171)
 pin=v3(.0415,-.0354,.006)
 angle=33.7
 fold=mv(Rx(-7.17)@Ry(3.7)@Rz(angle*roll),pos-pin)+pin
 up=pos.copy()
 up[:,2]-=.0123*ease(x,.104,.17)
 up[:,2]+=.0084*ease(x,.128,.203)*np.clip(21.*y+.125,-.4,1.)
 up[:,1]-=.147*(y+.009)*ease(x,.108,.212)
 up[:,2]-=z*.086*ease(x,.111,.203)
 selected=ease(src['w'][:,j].astype(float),33,203)
 q=up+(fold-up)*ease(roll,.001,.791)[:,None]
 d=((q-pos)*selected[:,None])@P.T
 print('fitted',b.key,np.max(np.linalg.norm(d,axis=1)).round(4))
 return d
def verify(b):
 v=palm(role(556))
 key='detail556'
 with np.load(NEAR/(key+'.npz')) as f:
  raw=f['fit'].copy();raw+=np.float32(v)
 np.save(NEAR/'rest556.npy',raw)
 src=np.load('geometry/people/'+b.key+'.npz')
 q=sample(b,(np.arange(757,855)-1)/24)
 mask=src['w'][:,16]>155
 L=q.loc(16)[:,None]+np.einsum('njk,mk->nmj',q.Q[:,16],src['v'][mask]+v[mask]-b.sk[16,0])
 head=src['v'][src['w'][:,5]>144]-b.sk[5,0]
 u=mv(trans(q.Q[:,5])[:,None],L-q.loc(5)[:,None])
 d=cKDTree(head).query(u)[0].min(1)
 print('clearance',d.min().round(5),q.fr()[d.argmin()],u[51].mean(0).round(4),u[51].min(0).round(4),u[51].max(0).round(4))
 a=trans(q.Q[:,15])@q.Q[:,16]
 vec=unit(mv(a,b.B[16]))
 print('Wrist',np.rad2deg(np.arccos(np.clip((unit(q.B[15])*vec).sum(1),-1,1))).max().round(3))
 binding(556,b,[13,14,15,16])
if __name__=='__main__':verify(shade())
