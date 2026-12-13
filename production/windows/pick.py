from projected import *
swath=np.load(P/'laid.npz')
for i,(k,v,sc,r) in enumerate(zip(swath['index'],swath['v'],swath['scale'],swath['r'])):
 if v[1]<50:continue
 name=swath['names'][k];q=np.load(P/(name+'.npz'))
 xyz=(q['v']*sc)@Rotation.from_euler('xyz',r).as_matrix().T+v
 x=camera(camvec(277,1648),xyz)
 if x[:,0].min()>691 or x[:,0].max()<0:continue
 print(i,name[:7],v.round(0).astype(int),'px.',np.array([*x.min(0),*x.max(0)]).round(0).astype(int), 'peak', x[x[:,1].argmin()].round().astype(int))
