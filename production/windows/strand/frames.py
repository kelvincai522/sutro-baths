from basin import *
xs=np.array([-52.,-44.,-39.,-36.,-32.,-29.,-27.,-24.,-20.])
for f in (1,36,65,86,94,100,109,120,130,150):
 yb=[]
 for px in xs:
  pp=camera(camvec(f,1280),np.column_stack([np.full_like(yy,px),yy,np.ones_like(yy)*1.32]))
  s=(pp[:,1]<720)&(pp[:,1]>0.)&(pp[:,0]>0)&(pp[:,0]<1280)
  yb.append(np.min(yy[s],initial=0.))
 print(f,np.array(yb).round(1))
