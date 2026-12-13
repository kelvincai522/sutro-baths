import os,sys
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np, cv2
from pathlib import Path
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).resolve().parents[1];base=Path(__file__).resolve().parent
q=np.load(ROOT/'geometry'/'sub8.npy')
def proj(f,v):
 x,y,z,r,p,roll,lens,focus=q[f-1,:]
 m=Rotation.from_euler('ZXZ',[-r,90.+p,roll],degrees=True).as_matrix()
 c=(v-[x,y,z])@m
 uv=c[:,:2]*np.array([1,-1])/np.maximum(.01,-c[:,2:])*lens*3840./36.+[1920.,1080.]
 return np.column_stack((uv,-c[:,2],lens*3840./36./np.maximum(.01,-c[:,2])))
def load(f):
 b=base/'oldgas.npz'
 with np.load(b) as dat:
  p=dat['p'][f-432]
  r=dat['gas']*np.clip(-p[:,2]*9.65-.21,0.,1.)
 out=proj(f,p)
 bg=np.column_stack([out[:,:3],out[:,3]*r])
 with np.load(ROOT/'impact'/'banks'/'ribbon'/f'{f:04}.npz') as dat:
  grains=dat['grains'];rows=grains[grains[:,7]<-.5]
 import json
 origin=json.loads((ROOT/'data'/'pearl_dive'/'domain.json').read_text())['origin']
 out=proj(f,rows[:,:3]*[-1,-1,1]+np.r_[origin,0.])
 trail=np.column_stack([out[:,:3],out[:,3]*rows[:,6]])
 return bg,trail
def image(f,h=720):
 a=cv2.imread(str(ROOT/'previews'/'viewG'/f'{f:04}.jpg'))
 if a is None:return np.zeros((h,16*h//9,3),dtype='uint8')
 return cv2.resize(a,(16*h//9,h),interpolation=cv2.INTER_AREA)
def filter(t):
 x,y,z,r=t.T
 return t[(x>0)&(x<3840)&(y>0)&(y<2160)&(z>.01)&(r>.35)]
def main(fs):
 h=720
 for f in fs:
  views=list(map(filter,load(f)))
  bg=image(f,h)
  mask=np.zeros_like(bg)
  for c,d in zip([(44,255,255),(255,147,91)],views):
   for x,y,z,r in d:
    cv2.circle(mask,(round(x*h/2160.),round(y*h/2160.)),max(1,round(r*h/2160.)),c,1,cv2.LINE_AA)
   p=d[:,3]
   count=np.histogram(p,bins=(0,.6,1.,2.,3.,4.,6.,8.,12.,20.,1000.))[0]
   print(f,c,len(d),count.tolist(),'area',round(np.sum(np.pi*p*p)),'ahead',int((d[:,0]<1080.).sum()))
  overlay=cv2.addWeighted(bg,.74,mask,.69,0)
  cv2.imwrite(str(base/f'seen{f}.jpg'),overlay,[1,96])
if __name__=='__main__':main(list(map(int,sys.argv[1:])))
