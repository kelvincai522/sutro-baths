from vocalis import *
h=np.load(P/'hand136.npz')
r=np.load(P/'rail136.npy')
v=np.load(MODELS/'sm08.npz')
l=np.load(P/'liveliness136.npz')
p=v['v']+l['bodybase']+l['body']*.738+r
tr=v['f'];tr=tr[v['w'][:,16][tr].max(1)>15]
d=np.linalg.norm(p[tr]-p[np.roll(tr,1,axis=1)],axis=2)
for key,a in [('dip',h['fold']*.65+h['oppose']*.819),('rise',h['unroll']*.52+h['oppose']*.45)]:
 u=p+a
 e=np.linalg.norm(u[tr]-u[np.roll(tr,1,axis=1)],axis=2)
 w=e/d
 print(key,np.percentile(w,[0,.1,1,5,50,95,99,99.9,100]),'max mm',np.abs(e-d).max()*1e3)
