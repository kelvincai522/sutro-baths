from probe import *
import cv2,ctypes as ct
from ctypes import c_void_p as ptr,c_int as it
cv2.setNumThreads(1)
lib=ct.CDLL(str(TMP/'raster.so'))
lib.shade.argtypes=[it,it,it,ptr,ptr,ptr,ptr,ptr,ptr,it]
lib.shade.restype=None
def dots(v,c):
 return np.maximum(v@unit(c),0.)
def draw(a,uv,cdir,h,wid,mode=0,faces=None,colors=None,depth=None,im=None):
 n=np.cross(a[faces[:,2]]-a[faces[:,1]],a[faces[:,0]]-a[faces[:,1]])
 N=np.stack([np.bincount(faces.ravel(),np.repeat(n[:,k],3),minlength=len(a)) for k in range(3)],axis=1)
 N/=np.maximum(np.linalg.norm(N,axis=1),1.e-11)[:,None]
 albedo=np.array([[108,153,213],[180,156,120],[43,48,149],[208,210,220],[37,40,49],[39,36,43],[97,49,42],[213,215,218],[83,92,163],[248,233,215],[250,92,71]])
 vertex=np.zeros(len(a),dtype='i')
 vertex[faces]=colors[:,None]
 light=unit([-.38,-.72,.84])
 refl=unit(light+unit(cdir))
 rgb=albedo[vertex]*(.42+.58*dots(N,light)+.28*dots(N,cdir)+.19*dots(N,[.25,.5,-.5]))[:,None]+(42*dots(N,refl)**36)[:,None]
 if im is None:
  im=np.full((h,wid,3),[46,37,28],'B')
 if depth is None:
  depth=np.full((h,wid),1e8,'f')
 data=[np.ascontiguousarray(x,'f') for x in (uv,rgb,a[:,2])]
 ff=np.ascontiguousarray(faces,dtype='i')
 lib.shade(wid,h,len(ff),data[0].ctypes.data,ff.ctypes.data,data[1].ctypes.data,data[2].ctypes.data,im.ctypes.data,depth.ctypes.data,mode)
 return im,depth
def panel(a,t,n,P,M,v=None,view='cam',scale=1.55,mode=4,wh=(444,338),center=None,at=3,water=True,text=None):
 w,h=wh
 if v is None:v=a.skin(P,M)
 if center is None:center=P[at]
 if view=='cam':
  uv=a.projected(v[None],np.array([t]),water)[0]
  cp=a.projected(center[None],np.array([t]),water)[0]
  uv[:,:2]=(uv[:,:2]-cp[:2])*scale+[w*.5,h*.5]
  cam=a['camera'][int((t-.5)*4),:3,3]-center
 else:
  cdir={'side':[0,-1,0],'top':[0,0,1],'front':[-1,0,0],'back':[0,1,0],'down':[0,0,-1]}.get(view,None) if isinstance(view,str) else view
  cam=unit(np.asarray(cdir))
  up=unit(np.array([0.,0.,1.] if abs(cam[2])<.8 else [0.,1.,0.]))
  right=unit(np.cross(up,cam))
  down=unit(np.cross(right,cam))
  uv=(v-center)@np.stack([right,down,-cam],axis=1)
  uv=uv*[scale,scale,1]+[w*.5,h*.5,4]
 img=None
 if mode==4:img=np.full((h,w,3),[122,112,38],'B')
 im,dp=draw(v,uv,cam,h,w,mode=mode,faces=a.tri,colors=a.mat,im=img)
 cv2.putText(im,('%s  F%g'%(n,t)) if text is None else text,(5,20),cv2.FONT_HERSHEY_SIMPLEX,.52,(218,235,236),1,cv2.LINE_AA)
 return cv2.copyMakeBorder(im,1,1,1,1,cv2.BORDER_CONSTANT,value=(3,6,8))
def sheet(images,ncol,name):
 assert len(images)%ncol==0
 output=np.vstack([np.hstack(images[i:i+ncol]) for i in range(0,len(images),ncol)])
 cv2.imwrite(str(TMP/(name+'.jpg')),output,[cv2.IMWRITE_JPEG_QUALITY,97])
def show(f,actors=IDS,new=False,old=False,out='act',ncol=3,**kw):
 im=[]
 for n in actors:
  a=Data(n)
  p,r=a.frames(f,new)
  if old:P,R=a.frames(f)
  for k,t in enumerate(f):
   if old:im.append(panel(a,t,n,P[k],R[k],**kw))
   im.append(panel(a,t,n,p[k],r[k],**kw))
 sheet(im,ncol,out)
def hands(n=288):
 from catchturn import PALM
 a=Data(n);im=[]
 for s,j in [(1,9),(-1,16)]:
  v=(a.v-a.sk[j,0])@PALM[s]
  cp=np.array([.087,-.018,.0])
  for view in ('top','side','down'):
   im.append(panel(a,1,n,None,None,v=v,view=view,mode=0,wh=(470,254),center=cp,scale=1700.,text='L' if s>0 else 'R'))
 sheet(im,3,'hands')
if __name__=='__main__':
 hands()
 show(np.array([1.,14.,27.,43.,49.,59.]),new=False,out='before',ncol=3,scale=1.63,wh=(487,294))

def together(f,ts=(288,293,294),rows='group',scale=1.,wh=(1210,480),mode=4,offset=None,each=1,kinds=(False,True)):
 frames=[]
 actors=[Data(n) for n in ts]
 for new in kinds:
  movie=[]
  for a in actors:
   p,r=a.frames(f,new)
   movie.append((a,p,r))
  frames.append(movie)
 allpan=[]
 for k,t in enumerate(f):
  w,h=wh
  if offset is None:
   points=np.stack([p[k,5] for _,p,_ in frames[0]])
   head=actors[0].projected(points[None],np.array([t]))[0,:,:2].mean(0)
   delta=-head*scale+[w*.5,h*.37]
  else:delta=-np.asarray(offset)
  for new,m in zip(kinds,frames):
   im=np.full((h,w,3),[123,116,42],'B')
   depth=np.full((h,w),1e8,'f')
   for a,p,r in m:
    v=a.skin(p[k],r[k])
    uv=a.projected(v[None],np.array([t]),mode==4)[0]
    uv[:,:2]=uv[:,:2]*scale+delta
    cam=a['camera'][int((t-.5)*4),:3,3]-p[k,3]
    im,depth=draw(v,uv,cam,h,w,mode=mode,faces=a.tri,colors=a.mat,depth=depth,im=im)
   cv2.putText(im,('new' if new else 'old')+' F%g'%t,(5,22),cv2.FONT_HERSHEY_SIMPLEX,.55,(222,232,234),1,cv2.LINE_AA)
   allpan.append(cv2.copyMakeBorder(im,1,1,1,1,cv2.BORDER_CONSTANT,value=(3,6,8)))
 sheet(allpan,each,rows)
