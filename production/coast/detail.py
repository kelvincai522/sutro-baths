"""Fine costume relief and anatomical pigmentation for the last two camera passes."""
import sys,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
os.environ['OPENBLAS_NUM_THREADS']='1'
from neardeck import *
from filigree import crew,Ornament
from outfitprep import comb,Scalp,Detail,norm
from grooming import normals
from scipy.spatial import cKDTree
import grooming3
import numpy as np
crew.update(named)
def smooth(z):
    z=z.clip(0.,1.)
    return z*z*(3.-2.*z)
def spot(x,y,z,ox,oy,oz,w,h,d):
    return np.exp(-((x-ox)/w)**2-((y-oy)/h)**2-((z-oz)/d)**2)
def pigment(a):
    points=a.body
    x,y,z=points.T;x=abs(x)
    ex,ey,ez=a.e
    mouth=a.view('mouth').mean(axis=0)
    scale=(ez-mouth[2])/.073
    socket=spot(x,y,z,ex,ey+.002,ez,.025,.024,.016)
    lip=spot(x,y,z,.003,mouth[1]-.007,mouth[2],.027,.023,.009)
    nostril=spot(x,y,z,.008,mouth[1]-.013,mouth[2]+.022*scale,.012,.019,.0088)
    cheek=spot(x,y,z,ex+.01,ey+.008,ez-.034,.028,.035,.029)
    jaw=spot(x,y,z,.022,ey+.014,ez-.092*scale,.038,.053,.029)
    ear=spot(x,y,z,.086,ey+.08,ez-.02,.015,.025,.043)
    hairline=spot(x,y,z,.045,ey+.048,ez+.068*scale,.087,.069,.027)
    neck=spot(x,y,z,.003,ey+.036,ez-.146,.067,.058,.043)
    shade=.31*socket+.174*lip+.19*nostril+.054*cheek+.14*ear+.173*neck+.135*hairline
    if not a.female:shade+=.098*jaw
    warmth=.217*lip+.088*nostril+.116*cheek+.175*ear+.023*neck+.051*socket
    w=a.src['w'].astype(float)/255.
    palm=w[:,9]+w[:,16];elbow=4.*(w[:,8]*w[:,7]+w[:,14]*w[:,15])
    warmth+=.053*elbow+.089*palm
    shade+=.048*elbow+.079*palm
    col=np.stack((1.-shade+.365*warmth,1.-shade-.764*warmth,1.-shade-.821*warmth),-1).clip(.421,1.18)
    # Deform the texture with the same rest positions as the body.
    return np.asarray(col,dtype='f')
def fabric(a):
    v=a.body
    x,y,z=v.T;z=z+a.meta['hip'][2]
    cuts=np.isin(a.material,[a.original.index(k) for k in ('cloth','piping','logo') if k in a.original])
    ff=a.faces0[cuts];nn=normals(v,ff)
    used=np.unique(ff)
    s=np.sign(x);w=a.src['w']/255.
    hem=float(a.meta.get('hem',.694))
    arm=w[:,7]+w[:,14]
    hip=np.exp(-((z-1.)/.171)**2)
    hip*=np.clip(1.74-np.abs(x)*3.,0.,1.)
    wrinkles=.0054*np.sin(125.*z+22.*x+2.4*np.sin(29.*x+3.1*y)+4.1*np.sin(11.*y-13.5*x))
    wrinkles+=.0028*np.sin(71.6*z+16.1*y+39.8*x+2.4*np.sin(x*32.+3.*z))
    wrinkles+=.00173*np.cos(127.*z-14.*y-41.57*x+3.14*np.sin(y*26.7))
    wrinkles=wrinkles*(.18+hip*.65+arm*.206)
    wrinkles+=.0035*np.exp(-((z-hem-.048)/.034)**2)*np.sin(79*x+69*y)
    # Keep the wool surface clear of skin and smooth over duplicated seams.
    d=(wrinkles+.001544+.00115*hip+.0015*arm).clip(-.0012,.012)
    if a.female:d*=.854
    skin=cKDTree(v[np.unique(a.faces0[a.material==a.original.index('skin')])])
    gap,inds=skin.query(v[used])
    d[used]=np.maximum(d[used],.0046-gap)
    v0=v[used]
    adj=cKDTree(v0)
    dist,ix=adj.query(v0,k=6)
    mass=np.exp(-(dist/.007)**2)
    mass=mass/np.maximum(1.e-5,mass.sum(1,keepdims=True))
    move=nn[used]*d[used,None]
    off=np.sum(move[ix]*mass[:,:,None],axis=1)
    a.fit=np.zeros_like(v,dtype='f')
    a.fit[used]=off
    if 'piping' in a.original:
        trim=np.full(len(v),.042,dtype='f')
        piping=a.ids('piping')
        trim[used]=cKDTree(v[piping]).query(v[used])[0].clip(0.,.042)
        # The double band is clearest on the trunks above the knee.
        trim[z>1.03]=.042
        return trim
    return np.full(len(v),.042,dtype='f')
def dress(n):
    a=Ornament(n)
    grooming3.eye(a)
    if n in (536,547,555,558,582):
        from scipy.interpolate import PchipInterpolator
        # Fit a parted moustache to the actual philtrum and cheek of the attendant.
        v=a.view('skin');z=a.view('mouth')[:,2].mean()
        print('Upper lip surface',n,a.view('mouth').mean(0))
        start=len(a.p)
        grooming3.brush(a)
        skin=v[(v[:,2]>z-.019)&(v[:,2]<z+.03)&(v[:,1]<a.e[1]+.032)]
        dist=lambda t: np.linalg.norm((skin[:,[0,2]]-np.array([t,z+.012])*1.)*np.array([1.,1.9]),axis=1)
        rr=np.linspace(0,.046,13)
        vel=np.array([np.percentile(skin[np.argsort(dist(t))[:9],1],15.) for t in rr])
        correction=vel-np.interp(rr*1000,[0,6,12,16,21,27,31,41,49],[-155.3,-155.4,-154.3,-152.,-149.,-145.1,-141.4,-134.3,-126.6])*.001
        for q in a.p[start:]:
            q[:,1]+=np.interp(abs(q[:,0]),rr,correction)-.0008
            if n in [547,555]:
                q[:,2]-=.0063*np.clip((abs(q[:,0])-.013)/.021,0,1.)**1.1
                q[:,0]*=.847
            if n in (536,582):
                q[:,2]-=.0181*np.clip((abs(q[:,0])-.02)/.024,0,1.)**1.9
                q[:,2]=z+(q[:,2]-z)*.782
                q[:,1]+=.00142
    hh=Detail(a.key,10487+n*29)
    scale,dx=norm(hh)
    if 'hat' not in a.original:comb(hh,Scalp(hh),n)
    hh.wet(rate=.36 if n in swimming else (.3 if n in riding else .206),amount=1.212)
    vv=np.vstack(hh.verts)*scale+dx
    f=np.vstack(hh.faces);w=np.vstack(hh.weights)
    m=np.array([a.idx(k) for k in ('locks0','locks1','locks2','locks3','liquid')])[np.concatenate(hh.ids)]
    a.add(vv,f,w,m)
    braid=fabric(a)
    u='detail'+str(n);rec=a.save0(u)
    data=pigment(a)
    np.savez(NEAR/(u+'_color.npz'),color=data,braid=braid)
    print(n,rec['name'],rec['key'],rec['verts'],rec['tris'],len(data),data.min().round(3),flush=True)
    return rec
if __name__=='__main__':
    info={k:dress(k) for k in passes}
    (NEAR/'extras.json').write_text(json.dumps(info,indent=1))
    print('Total',len(info),'bathers,',sum(p['verts'] for p in info.values()),'verts')
