from skin import *
def make():
 f=water(1)[iy:iy+201,ix:ix+169]
 assert (W-1,H-1)==(168*3,200*3)
 z0=np.load(out/'water+001.npy')[:,:,0]
 face=np.arange(W*H,dtype='i').reshape((H,W))[:-1,:-1].ravel()[:,None]+np.array([0,1,1+W,W],'i')
 cover=(np.arange(iy,iy+200)[:,None]*(len(x)-1)+np.arange(ix,ix+168)).ravel()
 waterbase=cv2.remap(B[iy:iy+201,ix:ix+169],*maps,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 shingle=waterbase+FILL*(soil-waterbase)
 positions=np.stack((X,Y,z0),axis=2).reshape(-1,3)
 np.savez(S/'plates/shell.npz',faces=face,cut=cover,p=positions,x=xx,y=yy,w=W,h=H,area=FILL.ravel(),old=waterbase.ravel(),bed=shingle.ravel(),ix=ix,iy=iy)
 print('vertices',len(positions),'faces',len(face),'replaces',len(cover))
if __name__=='__main__':make()
