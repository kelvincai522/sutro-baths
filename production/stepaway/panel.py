from gauge import *
from PIL import Image,ImageDraw
import ctypes
lib=ctypes.CDLL(str(d/'raster.so'))
r=lib.draw
r.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int]*3+[ctypes.c_void_p]
def draw(v,t,colors,center,direction,w,h,span):
    view=unit(np.asarray(direction))
    right=unit(np.cross(view,[0.,0.,1.]))
    down=unit(np.cross(view,right))
    R=np.stack([right,down,view],axis=0)
    cam=(v-center)@R.T*(h/span)+[w*.5,h*.5,0.]
    cam=np.require(cam,np.float64,['C'])
    ids=np.require(t,np.int32,['C'])
    rgb=np.require(colors,np.float32,['C'])
    out=np.empty((h,w,3),'uint8');out[:]=[45,51,69]
    r(cam.ctypes.data,ids.ctypes.data,rgb.ctypes.data,len(t),w,h,out.ctypes.data)
    return Image.fromarray(out)
def environment():
    vs=[];ts=[];cs=[];offset=0
    for key in ['Raised','Walkway','Handrails']:
        m=read(key)
        step=m['tri']
        vid,idx=np.unique(step,return_inverse=True)
        v=m['v'][vid];t=idx.reshape(-1,3)
        vs.append(v);ts.append(t+offset);offset+=len(v)
        color=np.tile([178,104,57],(len(t),1))
        if key=='Handrails':
            color[:]=[172,193,201]
            color[abs(v[t].mean(1)[:,1])<.25]=[173,121,58]
        cs.append(color)
    return np.vstack(vs),np.vstack(ts),np.vstack(cs)
def render(a,frames,cols,tag='sample',camera=(.66,.77,-.07),width=340,height=470,center=None,span=2.25,delta=None,displace=False):
    e,t0,c0=environment()
    t=np.vstack([t0,a.t+len(e)])
    colors=np.tile([212,153,113],(len(a.t),1))
    colors[a.mats>=6]=[47,99,97];colors[(a.mats>=1)&(a.mats<6)]=[69,47,41];colors[a.mats==7]=[199,199,118]
    colors=np.vstack([c0,colors]);dst=Image.new('RGB',(cols*(width+2),((len(frames)+cols-1)//cols)*(height+2)))
    for n,f in enumerate(frames):
        k=np.argmin(abs(a.p.f-f))
        ofs=delta(k) if delta is not None else 0.
        body=a.posed(k,delta=ofs)
        v=np.vstack([e,body])
        if center is None:
            eye=a.pos[k,0]*[.72,.2,1.]+[0.,0.,-.02]
        elif callable(center):eye=center(a,k)
        else:eye=center
        im=draw(v,t,colors,eye,camera,width*2,height*2,span).resize((width,height),Image.Resampling.LANCZOS)
        ImageDraw.Draw(im).text((5,5),'F%g'%f,fill='white')
        dst.paste(im,((n%cols)*(width+2),(n//cols)*(height+2)))
    dst.save(d/(tag+'.jpg'),quality=95)
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'all'
    a=Action();a.fit(mode)
    render(a,[304,318,331,343,354,365,374,381,386,391,394,397,400,404,408,412,418,424],6,mode,width=302,height=424)
