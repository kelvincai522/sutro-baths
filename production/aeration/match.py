from inspectfield import *
def old(f):
 d=np.load(base/'oldgas.npz')
 p=d['p'][f-432];rate=np.clip(-p[:,2]*9.65-.21,0.,1.)*d['gas']
 now=proj(f,p)
 return np.c_[now[:,:3],now[:,3]*rate,np.zeros(len(p))-1.]
def new(f,w):
 file=base/w/f'{f:04}.npy'
 if not file.exists():return
 data=np.load(file)
 uv=proj(f,data[:,:3])
 return np.c_[uv[:,:3],uv[:,3]*data[:,3],data[:,8]]
def board(tup):
 k=np.array([0,1,2])
 x,y,z,r,*_=tup.T
 return tup[(x>0)&(x<3840)&(y>0)&(y<2160)&(z>.026)&(r>.32)]
def exposure(f,w,h=498):
 views=[old(f),new(f,w)]
 rows=[]
 for initial,d in enumerate(views):
  b=board(d);x,y,depth,radius,ids=b.T
  im=image(f,h) if f<=470 else np.zeros((h,16*h//9,3),np.uint8)
  mask=np.zeros_like(im)
  boost=2.06
  res=boost*h/2160.
  for x,y,z,r,k in b:
   vals=[(96,203,170),(27,159,222),(248,190,68),(98,127,228),(172,202,255),(236,167,228)]
   color=vals[int(k)+1]
   cv2.circle(mask,(round(x*h/2160),round(y*h/2160)),max(1,round(r*res)),tuple(int(c*min(1.,r*.71)) for c in color),-1,cv2.LINE_AA)
  rows.append(cv2.addWeighted(im,.3,mask,.99,0))
  print(f,initial,len(x if isinstance(x,list) else b),'area',int(np.pi*np.sum(radius**2)),'ambient',int(np.pi*np.sum(radius[ids==-1]**2)),'p99',round(float(np.percentile(radius,99)),3),'large',int((radius>5).sum()))
 combined=np.hstack(rows)
 cv2.imwrite(str(base/w/f'test{f}.jpg'),combined,[1,94])
 return combined
if __name__=='__main__':
 for f in sys.argv[2:]:exposure(int(f),sys.argv[1])
