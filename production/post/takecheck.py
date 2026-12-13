"""Export equal-scale sections of two film frames with the same display transform applied to both."""
from sealook import *
def printpair(a,b,f,rect,file,w=0):
 x,y,r,s=rect
 path=ROOT.parent/'outputs'/'Previews'
 arr=[]
 for key in [a,b]:
  im=read(ROOT/'frames'/key/('%04d.exr'%f))
  p=process(im,f,'F')
  diff=p[y:s,x:r]
  if w>0:diff=resize(diff,w)
  arr.append(diff.copy())
  if key==b:
   write(path/(file+'-frame.jpg'),resize(p,1920),99)
 sep=np.zeros_like(arr[0][:,:6])+.076
 write(path/(file+'.jpg'),np.hstack([arr[0],sep,arr[1]]),99)
 print(path/(file+'.jpg'))
if __name__=='__main__':printpair('UHD','ProofSea',465,(1620,333,2970,1460),'Dive-wool',801)
