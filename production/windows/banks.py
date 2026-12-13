from foregroup import *
from station import *
def measure():
 xx,yy=np.meshgrid(np.arange(-594.,28.),np.arange(-230.,1050.))
 tr=Transformer.from_crs(26910,4269,always_xy=True)
 with rasterio.open(D/'cudem.tif') as src:
  tx,ty=tr.transform(xx+542800.,yy+4181500.)
  col,row=~src.transform*(tx,ty)
  i=int(col.min())-4;j=int(row.min())-4
  w=int(col.max())+6-i;h=int(row.max())+6-j
  tile=src.read(1,window=((j,j+h),(i,i+w)))
  z=ndi.map_coordinates(tile,[row-j-.5,col-i-.5],order=3)
 q=least_squares(residual,orig,max_nfev=150).x
 select=(z==ndi.maximum_filter(z,size=17))&(z>-1.42)&(xx<-70.)
 rows=np.column_stack((xx[select],yy[select],z[select]))
 print('peaks',len(rows))
 im=camera(q,rows)
 for a,b in zip(rows,im):
  if (a[1]>6. and 245.<b[0]<327.) or (a[0]<-93. and a[1]<51.):
   print(a.round(1),'p',b.round(1))
 np.savez(D/'searock.npz',x=xx[0],y=yy[:,0],z=z)
if __name__=='__main__':measure()
