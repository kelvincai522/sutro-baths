from chart import *
R=base/'ground'/'reef'
soil=np.load(R/'bed.npz');gx,gy,zm=soil['x'],soil['y'],soil['z']
def read(i):return np.memmap(R/'buf'/('%04d.fp16'%(i+381)),dtype='f2',mode='r',shape=(*zm.shape,4))
if __name__=='__main__':
 print(gx[:2],gy[:2])
 xs=np.arange(-49,-21,2)
 print('x',xs)
 for yy in (-53,-46,-40,-36,-33):
  i=np.searchsorted(gx,xs);j=np.searchsorted(gy,yy)
  ii=np.searchsorted(x,xs);jj=np.searchsorted(y,yy)
  b=zm[j,i];bed=B[jj,ii]
  print('Y',yy,'bed',bed.round(2),'sim',b.round(2))
  print('wave from raw at 100',np.around(read(100)[j,i,0].astype('f')+b,2))
  print('actual at 100',np.around(water(100)[jj,ii,0].astype('f'),2))
 for px,py in [(-47,-37),(-43,-37),(-40,-37),(-38,-37),(-36,-37),(-34,-37),(-32,-37)]:
  i=np.searchsorted(gx,px);j=np.searchsorted(gy,py)
  flow=np.array([read(f)[j,i] for f in range(20,185,10)]).astype('f')
  print(px,py,'h',flow[:,0].round(2),'u',flow[:,1].round(1))
