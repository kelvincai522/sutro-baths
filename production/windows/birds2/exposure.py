from preview import *
from westwind import track
def exposure(sc,i,f,w=203,h=113,aa=3,steps=16,zoom=1.):
 focus=sc.frame(i,f,data=True)[-1]
 samples=[sc.frame(i,f+t*.1235,w=w,h=h,zoom=zoom,focus=focus,data=True) for t in [-1.,-.5,0.,.5,1.]]
 accum=0.
 for q in (np.arange(steps)+.5)*4/steps:
  j=int(q);u=q-j
  v,screen,mesh,eye,_=samples[j]
  v2,screen2,_,eye2,_=samples[j+1]
  accum+=render((1-u)*v+u*v2,(1-u)*screen+u*screen2,mesh,(1-u)*eye+u*eye2,w,h,'lit',aa)
 return accum/steps
def sheet(sc,cells,label,ncol=6,w=194,h=117,aa=2,steps=11,zoom=1.):
 out=Image.new('RGB',((w+2)*ncol,(h+2)*math.ceil(len(cells)/ncol)),(14,30,52));d=ImageDraw.Draw(out)
 for j,(i,f) in enumerate(cells):
  px,py=(w+2)*(j%ncol),(h+2)*(j//ncol)
  im=exposure(sc,i,f,w,h,aa,steps,zoom)
  # A small low-pass comparable to a Blackman-Harris reconstruction.
  out.paste(pict(im),(px,py))
  d.text((px+4,py+3),'%d / %03d'%(i+1,f),(55,68,80))
 out.save(HERE/(sc.name+'_'+label+'.png'))
def metrics(sc):
 areas=[];bbox=[]
 for i in range(5):
  data=track(i); x=[]; coords=[]; shift=[]
  I=(3,4,0,1,2)[i]
  where=np.r_[1:141] if i<2 else np.r_[177:289]
  for f in where:
   ref=sc.raw(f)
   eye=ref['eye'];M=ref['mat'];l=ref['lens']
   p=ref['model%d'%I][:3,3]
   d=(p-eye)@M
   if d[2]>=0:continue
   cent=np.array([1920.+d[0]/-d[2]*l*3840/36,1080.+d[1]/d[2]*l*3840/36])
   v,screen,mesh,eye,focus=sc.frame(i,f,data=True,w=0,h=0)
   scr=screen[:,:2]+cent
   if scr[:,0].max()>0 and scr[:,0].min()<3840 and scr[:,1].min()<2160 and scr[:,1].max()>0:
    lo,hi=scr.min(axis=0),scr.max(axis=0)
    a=sc.frame(i,f-.1235,focus=focus,data=True)[1]
    b=sc.frame(i,f+.1235,focus=focus,data=True)[1]
    ptx=ref['body%d'%I]
    r=np.argmax(sc.mesh[i]['rest'][:,0]);l=np.argmin(sc.mesh[i]['rest'][:,0])
    x.append([f,*cent,*(hi-lo),np.linalg.norm((b-a)[:,:2],axis=1).max(),-d[2],ptx[l,2],ptx[r,2],*screen[l,:2],*screen[r,:2]])
    bbox.append((i,f,*lo,*hi))
  vals=np.array(x)
  print('bird',i+1,'visible',vals[0,0],vals[-1,0],'max w,h',vals[:,3:5].max(axis=0),'blur 0.247 90% peak',np.quantile(vals[:,5],[.9,1]),'min depth',vals[:,6].min(),'min peak frame',int(vals[np.argmin(vals[:,6]),0]))
  centres=vals[(0<vals[:,1])&(vals[:,1]<3840),0]
  print('centre first last',centres[0],centres[-1])
  np.savetxt(HERE/('loc%d.csv'%(i+1)),vals,fmt='%.5f',delimiter=',')
 allboxes=np.array(bbox)
 sep=[]
 for f in range(1,289):
  lines=allboxes[allboxes[:,1]==f]
  for j in range(1,len(lines)):
   for k in range(j):
    a,b=lines[j],lines[k]
    delta=np.maximum(np.maximum(0.,a[2:4]-b[4:6]),b[2:4]-a[4:6])
    sep.append((np.linalg.norm(delta),f,int(a[0]),int(b[0])))
 print('min bbox separation px',sorted(sep)[0])
if __name__=='__main__':
 sc=Scene('westwind')
 fn=sys.argv[1]
 if fn=='metrics':metrics(sc)
 if fn=='pair':sheet(sc,[(i,f) for f in range(81,122) for i in [0,1]]+[(1,f) for f in range(122,138)],'pass_4k',8,w=194,h=117,aa=3,steps=15)
 if fn=='trio':sheet(sc,[(i,f) for f in [183,188,196,204,212,219,224,226,229,232,235,238,241,244,247,250,253,256,259,262,265,268,271,274,277,280,283,286,288] for i in [2,3,4]],'return_4k',6,w=160,h=106,aa=3,steps=11)
 if fn=='close':sheet(sc,[(i,f) for i,a,b in [(0,111,121),(1,126,136)] for f in range(a,b)],'fastest',4,w=355,h=207,zoom=2.,aa=2,steps=29)
