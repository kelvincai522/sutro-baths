from panel import *


_HAIR=('Wet comb • 539','Damp ends • 539')


def _wave(p,v,tri,slots,body):
    # The same shallow wave carries the crown and the separate locks.
    # Leave the cut edge at the temples and the strand roots in place.
    on=slots==5 if body else (slots>=3)&(slots<=6)
    ids=np.unique(tri[on])
    eye=p.sk[[23,24],0].mean(0)
    scale=p.lengths[5]/.18755
    coords=(v-eye)/scale
    x,y,z=coords[ids].T
    n=unit(xyz(1.48*x,y-.081,.91*(z-.011)))
    top=ramp(z,-.011,.086)
    fringe=ramp(y,.119,.013)*ramp(z,.006,.059)
    back=ramp(y,.118,.171)*ramp(z,.075,-.008)
    edge=np.maximum(ramp(z,.013,.063),back*ramp(y,.154,.181))
    seam=x+.036-.201*y+.008*np.sin(34.*y)
    part=pulse(seam,0.,.010)*ramp(y,.154,.037)
    crest=pulse(seam,.026,.029)*pulse(y,.026,.079)
    wave=pulse(x+.45*y,.035,.051)*pulse(y,.135,.057)
    curl=np.sin(262.*seam+67.*z)+.56*np.sin(321.*x-116.*y+92.*z)
    lift=.00135+.00112*curl+.00567*crest+.00348*wave-.00211*part
    sweep=xyz(.0067*fringe+.0046*top-.0019*back,
              .0049*fringe-.0022*back,
              .0015*crest-.0057*back)
    d=sweep-n*dot(n,sweep)[:,None]+n*np.maximum(.00054,lift)[:,None]
    comb=np.zeros_like(v)
    loose=np.zeros_like(v)
    comb[ids]=d*edge[:,None]*scale
    if not body:
        for n,ix in B._strand_groups(v,tri,slots):
            line=coords[ix].reshape(len(ix),n//3,3,3).mean(2)
            x,y,z=np.moveaxis(line,-1,0)
            normal=unit(xyz(1.48*x,y-.081,.91*(z-.011)))
            u=np.linspace(0.,1.,n//3)[None,:]
            g=246.*x-74.*y+71.*z+1.2*np.sin(41.*y)
            phase=np.sin(np.arange(len(ix))[:,None]*59.299+17.)
            tips=ramp(u,.53,1.)
            volume=(.00115+.00105*np.cos(g)+.0004*phase)*np.sin(u*2.91)**1.62
            side=-.00183*np.sin(g)*ramp(u,.0,.42)+.00057*phase*tips
            pull=xyz(side,.00164*tips,-.00246*tips)
            pull-=normal*dot(normal,pull)[:,:,None]
            offset=pull+normal*volume[:,:,None]
            comb[ix]+=np.repeat(offset*scale,3,axis=1)
            flow=xyz(.00215+.00071*np.cos(g),.00065*phase,.00052*np.sin(g))
            loose[ix]=np.repeat(flow*(scale*tips)[:,:,None],3,axis=1)
    return comb,loose

def display():
    p=baseline();eye=p.sk[[23,24],0].mean(0)
    dst=Image.new('RGB',(4*356,3*382))
    for j,key in enumerate(('body','trim')):
        m=read(key)
        d,z=_wave(p,m['raw'],m['tri'],m['mat'],key=='body')
        print(key, 'comb max',length(d).max(),'drift',length(z).max())
        m['comb']=d;m['drift']=z
        mat=m['mat']
        if j==0:
            body=m
            col=np.array([[218,155,129],[98,124,167],[88,66,43],[212,200,193],[69,39,28],[59,36,35],[29,97,89],[29,97,89],[200,200,202]])[mat]
            continue
        trim=m
        fine=np.array([[77,45,36],[77,45,36],[97,55,39],[48,30,30],[68,39,35],[109,57,35],[133,78,46],[174,146,123]])[mat]
    v=np.vstack([body['v'],trim['v']]);comb=np.vstack([body['comb'],trim['comb']]);drift=np.vstack([body['drift'],trim['drift']])
    c=np.vstack([col,fine])
    t=np.vstack([body['tri'],trim['tri']+len(body['v'])])
    for i,vec in enumerate(((.23,.95,-.3),(.87,-.47,-.18),(.45,-.9,-.81))):
        for j,(slide,loose) in enumerate([(0.,0.),(1.,.0),(1.,.8),(1.,-.8)]):
            z=v+comb*slide+drift*loose
            im=draw(z,t,c,eye+[0.,.083,.012],vec,712,764,.31).resize((356,382),Image.Resampling.LANCZOS)
            dst.paste(im,(j*356,i*382))
    dst.save(Path(__file__).resolve().parent/'style.jpg',quality=96)
if __name__=='__main__':display()
