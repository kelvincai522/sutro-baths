import numpy as np
def projection(x,p):
 a,b,l,f=p[...,3],p[...,4],p[...,6],p[...,7]
 ca,sa=np.cos(np.deg2rad(a)),np.sin(np.deg2rad(a))
 cb,sb=np.cos(np.deg2rad(b)),np.sin(np.deg2rad(b))
 dx,dy,dz=np.moveaxis(x-p[...,:3],-1,0)
 xx=dx*ca-dy*sa
 y0=dx*sa+dy*ca
 y=cb*y0+sb*dz
 z=cb*dz-sb*y0
 return np.stack((.5+l/36*xx/y,.5-l/(36*9/16)*z/y,y),axis=-1)
def dry():
 p=np.load('geometry/route.npy')
 for name,idx,n,j,k in [('featured',0,0,386,471),('longpool',20,2,492,580),('featured',1,0,683,754)]:
  d=np.load('geometry/perf/'+name+'_touch.npz')
  pts=d['p'][idx,:,n].copy()
  yy=projection(pts,p)
  for f in range(j,k,5):print('%.2f'%(f/24.),np.round(pts[f],2),np.round(yy[f],3))
if __name__=='__main__':dry()
