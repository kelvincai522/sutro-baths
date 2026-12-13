from tailor import *
from hold import touched
@lru_cache(None)
def color(k):
 m=mesh(k)
 swatches=np.array([[224,154,118],[123,128,94],[102,54,51],[225,218,209],[78,59,55],[92,58,37],[177,69,59],[171,66,54],[155,55,44],[50,37,29],[91,46,31]],float)
 if k==497:swatches=np.vstack([[31,39,49],swatches[:6],[197,72,54],[236,226,203],[169,63,53],[103,65,43]])
 return cast(swatches[m.mi])
def stage(k,frame,q=None):
 h=skirt(k);i=I(frame)
 if q is None:m=mesh(k);v=m.v[i].astype(float)
 else:
  m=touched(k);v=m.v[i].astype(float)
  g=fade(time[i],145.,151.5,206.5,214.)
  v[h.ids]+=g*(q[i,h.mapid]-v[h.ids])
 return world(m,v,frame)
def preview(frame,k,cloth=None,zoom=2.,size=(280,320),offset=(0.,0.),centered=True,projection=None,bg=(61,67,73)):
 W,H=np.rint(size).astype(int)
 img=np.empty((H,W,3),float);img[:]=bg;zbuf=np.full((H,W),1.e10)
 eye=cast(scene.camera[I(frame),:3,3])
 if centered:
  base=project(world(mesh(k),np.array([.0,.0,-.064]),frame),frame)[:2]
 else:base=center(frame)
 base=base+offset
 for actor in (pair if isinstance(cloth,dict) else [k]):
  q=cloth.get(actor) if isinstance(cloth,dict) else cloth
  m=mesh(actor);c=color(actor)
  v=cast(stage(actor,frame,q));tri=cast(m.tri,'i')
  screen=cast(project(v,frame));screen[:,:2]=(screen[:,:2]-base)*zoom+np.array([W,H])*.5
  lib.draw(len(v),addr(v),addr(screen),len(tri),addr(tri),addr(c),addr(img),addr(zbuf),W,H,addr(eye))
 return np.clip(img,0,255).astype('uint8')[:,:,::-1].copy()
def panel(k,name,poses,frames,scale=2.,cols=4,size=(240,275),offset=(.0,.0)):
 imgs=[]
 for f in frames:
  imgs.append(label(np.hstack([preview(f,k,q,scale,size,offset) for q in poses]),f))
 series(imgs,name,cols=cols)
def main():
 name=sys.argv[1]
 poses={}
 for k in pair:
  l,q,v=solve(k,name)
  poses[k]=q
  panel(k,name+'_'+str(k),[None,q],[146,149,152,155,158,161,164,167,170,173,176,179],scale=1.75,cols=3,size=(219,229))
  panel(k,name+'_details'+str(k),[q],[151,156,161,166,171,176],scale=3.7,cols=3,size=(440,433))
 panel(497,name+'_both',[{496:None,497:None},poses],[146,150,156,162,168,174,180,186,192,198],scale=1.36,cols=2,size=(392,511),offset=(0.,-43.))
if __name__=='__main__':main()
