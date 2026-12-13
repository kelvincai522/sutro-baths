from motion import *
def hands(key,ang=-76.,yaw=79.,dy=-.336,dh=.018,verbose=False):
 b=Body(key,np.float64([0.,1.]))
 data=np.load('geometry/people/'+key+'.npz')
 vv=data['v'];wt=data['w']
 m=wt[:,9]>175;hand=vv[m]
 orig=hand-b.sk[9,0]
 rot=Rx(ang)@Rz(-yaw)@b.corr[9]
 p=orig@rot.T+np.array([.0,dy+.390,1.031+dh-.985])
 edge=(abs(p[:,1])<.08)
 if verbose:
  print(key,len(p),'local bounds (mm)',(p.min(0)*1000).round(1),(p.max(0)*1000).round(1),'below',round(28.5-p[edge,2].min()*1000.,1))
  for x in np.arange(-.178,.107,.016):
   ok=abs(p[:,1]-x)<.008
   if ok.any():print(round(x*1000),'within',(p[ok,2].min()*1000).round(2),(p[ok,2].max()*1000).round(2))
 return p
if __name__=='__main__':
 for key in ['sm08','sm05','sm11']:
  p=hands(key,verbose=True)
def palm(k=0,extra=0):
 k=['sm08','sm05','sm11','bf04','bm05','bm04'][k] if isinstance(k,int) else k
 b=Body(k,np.float64([0.,1.]))
 data=np.load('geometry/people/'+k+'.npz')
 vv=data['v'];wt=data['w'];m=wt[:,9]>179
 return (vv[m]-b.sk[9,0])@b.corr[9].T
def testPalm(p,pitch,roll,yaw,cx,cz,width=.08):
 q=p@(Ry(roll)@Rx(pitch)@Rz(-yaw)).T
 y=q[:,1]+cx;z=q[:,2]+cz
 sdf=np.maximum(z,np.abs(y)-width)
 print('sdf',round(sdf.min()*1000.),' #inside', (sdf<-.001).sum(),' #on', (abs(sdf)<.006).sum(),'extrema-z', np.round(z.min()*1000),np.round(z.max()*1000),'finger z',z[y.argmin()].round(3),'shadow',np.round(np.percentile(z[np.abs(y)<.046],[.5,15,30])*1000.))
