"""The north gallery. Costume fitting and balcony joinery.

The cut of each sleeve is measured in a representative pose, then carried
back into the bind pose. The deformation stays ahead of the existing rig.
All measurements are metres. No drivers, scripts or simulation at playback.
"""
from pathlib import Path
import json
from math import sin,cos,sqrt,pi
import numpy as np

ROOT=Path(__file__).resolve().parent
GEO=ROOT/'geometry'
TAU=2*pi
FULL={129,130,131,134,135,136,141,142,144,145,146}
HERO={129,130,131,132,133,134,135,136,137,138}
GATE=(739,751)

def blend(a,b,s):
    return a+(b-a)*s

def ease(x,a=0.,b=1.):
    u=np.clip((x-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)

def bell(x,c,w):
    return np.exp(-((x-c)/w)**2)

def size(a):
    return np.maximum(np.linalg.norm(a,axis=-1),1.e-12)

def unit(a):
    return a/size(a)[...,None]

def dot(a,b):
    return (a*b).sum(axis=-1)

def normals(v,tri):
    p=v[tri]
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    return unit(np.stack([np.bincount(tri.ravel(),np.repeat(s,3),len(v)) for s in n.T],axis=1))

def frame(axis,near):
    a=unit(axis)
    b=unit(np.cross(a,near))
    return np.column_stack((a,b,np.cross(a,b)))

class Fitting:
    def __init__(self,k,src,det,v,dv,bones):
        self.k=k
        self.src=src
        self.det=det
        self.meta=meta=json.loads(str(src['meta']))
        self.style=meta['hat']
        self.female=meta['sex']=='female'
        self.coat=meta['coat']
        self.scale=meta['height']/1.7455
        self.i=int(meta['name'][-2:])
        self.mat=list(map(str,src['materials']))
        self.trim=list(map(str,det['mats']))
        self.rng=np.random.default_rng(54173+211*k)
        self.w=src['w'].astype(float)
        self.w/=self.w.sum(axis=1)[:,None]
        self.bind=src['v'].astype(float)
        self.trim0=det['v'].astype(float)
        self.rest=self.bind.copy()
        if len(det['fit']):self.rest+=det['fit']
        self.v=v.astype(float).copy()
        self.dv=dv.astype(float).copy()
        self.bones=bones
        self.sk=src['sk'].astype(float)
        self.joints=(bones[:,:3,:3]@self.sk[:,0,:,None])[:,:,0]+bones[:,:3,3]
        self.fixed=np.zeros_like(self.bind)
        self.air=np.zeros_like(self.bind)
        self.fixtrim=np.zeros_like(self.trim0)
        self.crease=np.zeros_like(self.bind)
        self.crease[:,2]=-1
        self.pattern=np.zeros_like(self.bind)
        self.offset=np.zeros_like(self.bind)
        self.breath=np.zeros_like(self.bind)
        self.faces=src['f']
        self.mi=src['mi']
        self.df=det['f']
        self.dmi=det['mi']

    def triangles(self,*which):
        return self.faces[np.isin(self.mi,[self.mat.index(m) for m in which if m in self.mat])]

    def points(self,*which):
        return np.unique(self.triangles(*which))

    def details(self,*which):
        return np.unique(self.df[np.isin(self.dmi,[self.trim.index(m) for m in which if m in self.trim])])

    def shape(self):
        w=self.w
        s=self.scale
        data=self.src
        armsum=w[:,7:10].sum(1)+w[:,14:17].sum(1)
        faces=self.triangles('cloth','shirt','ribbon')
        ids=np.unique(faces)
        normals0=normals(self.v,faces)
        sleeves=(self.v[ids,2]<self.joints[4,2]+.079*s)&(self.bind[ids,2]>-.18)
        ids=ids[sleeves]
        p=self.v/s
        for j,sign in ((7,1.),(14,-1.)):
            a=w[:,j:j+3].sum(1)
            idx=ids[(a[ids]>.012)&(self.bind[ids,0]*sign>.068)]
            p0=p[idx]
            q=a[idx]
            n=normals0[idx]
            shoulder,elbow,wrist=self.joints[j:j+3]/s
            up=elbow-shoulder
            fore=wrist-elbow
            u1,u2=unit(up),unit(fore)
            t=dot(p0-shoulder,u1)
            f=dot(p0-elbow,u2)
            t0=dot(self.rest[idx]-self.sk[j+1,0],unit(self.sk[j+1,1]-self.sk[j+1,0]))/s
            remain=dot(self.sk[j+1,1]-self.rest[idx],unit(self.sk[j+1,1]-self.sk[j+1,0]))/s
            wrist_safe=ease(remain,.062,.11)
            r=p0-shoulder-t[:,None]*u1
            v=p0-elbow-f[:,None]*u2
            x,y,z=(p0-shoulder).T
            x=x*sign
            side=sign*(p0[:,0]-elbow[0])
            outer=n[:,0]*sign
            front=-n[:,1]
            # A dart running from the shoulder slope to the hollow beneath
            # the arm. Vary the interval around the two front panels.
            seam=.13*(q-.49)+.51*(x+.011)+.114*(.024-z)
            seam+=.005*np.sin(24*y+self.i+sign)
            full=ease(q,.19,.89)
            safe=wrist_safe*ease(q,.02,.26)*ease(abs(self.rest[idx,0])/s,.095,.134)
            a0=ease(t-size(up)+f,-.136,.112)
            # Suppress the spherical biceps of the underlying figure. Use a
            # flatter shoulder, a square sleeve head and a clear armhole.
            if not self.female:
                d=np.zeros_like(p0)
                cap=bell(z,.067,.080)*ease(n[:,2],-.10,.60)
                lift=(.019*bell(x,.028,.053)+.005*bell(x,-.017,.074))*cap
                d[:,2]+=lift
                d[:,0]-=sign*.0073*bell(z,.012,.104)*ease(outer,.16,.86)*ease(x,.022,.056)
                d[:,1]-=.004*bell(x,.042,.051)*bell(z,-.018,.079)*front
                crease=.006*bell(seam,0.,.013)*ease(t,.188,.126)
                d-=crease[:,None]*n
                # Adjust the hang just above the bend and over the forearm.
                field=.89*ease(t,.017,.144)*full
                radius=.063+.004*ease(t,.165,.234)+.0053*(1-outer**2)
                target=(radius-size(r))*.76
                target=np.clip(target,-.009,.013)
                upper=(target*field)[:,None]*unit(r)
                target=np.clip(.065-size(v),-.007,.012)*ease(f,.21,.083)
                lower=(target*.69)[:,None]*unit(v)
                d+=blend(upper,lower,a0[:,None])
                d[:,0]-=.004*sign*bell(z,-.076,.067)*outer
                back=ease(u1[1],.037,.289)
                d[:,1]-=back*.039*bell(x,-.055,.089)*bell(y,-.063,.067)*bell(z,.001,.104)*ease(q,.86,.52)
                d[:,0]+=back*sign*.010*bell(x,-.076,.051)*bell(y,-.051,.094)*bell(z,-.013,.081)
                d[:,0]-=back*sign*.013*bell(x,-.018,.061)*bell(y,-.074,.067)*bell(z,-.098,.045)
                d[:,2]+=back*.011*bell(z,-.086,.048)*ease(q,.55,.14)*ease(front,.18,.70)
                # When both hands clasp behind the back, the outer cloth is
                # under tension. Pull the outside of that sleeve straight.
                axial=ease(t,.044,.133)*ease(t,.278,.191)*ease(q,.66,.97)
                rt=.063+.007*(1.-outer*outer)+.0035*np.sin(19.*t-18.*y)
                shell=r+d
                diff=rt-size(shell)
                d+=unit(r)*(np.clip(diff,-.015,.009)*axial*back*.76)[:,None]
                d[:,0]-=sign*.0067*back*bell(x,.084,.083)*bell(z,-.093,.076)*ease(outer,.18,.88)
            else:
                # Keep the higher leg-of-mutton sleeve, with pleats gathering
                # down to the fitted part above the elbow.
                theta=np.arctan2(y,x+.009)
                pinch=.008*np.cos(13*theta+25*t+.9*sin(sign+self.i))
                pinch+=.006*np.sin(8*theta-11*t)
                pinch=(pinch-.011)*bell(t,.064,.104)*full
                pinch+=.004*bell(seam,.023,.023)*ease(z,-.015,.083)
                gathers=.0053*bell(t,.063,.089)*np.cos(17*theta+15*t+.64*sign)
                piped=.0042*bell(t,.161+.01*np.sin(3*theta),.009)
                d=(pinch-.009*bell(seam,0.,.015)+full*(gathers+piped))[:,None]*n
                d[:,2]+=.004*bell(t,.024,.093)*ease(n[:,2],.17,.74)
            # Long shallow pulls from the axilla and irregular compressed
            # creases around the crook of the elbow, tapering at the button.
            ang=2.73*self.i+.69*sign
            phase=.0057*np.sin(ang-.5)
            amount=.63+.31*min(1.,size(u2-u1))
            along=t-size(up)
            inside=unit(u2-u1)
            bend=dot(n,inside)
            u=blend(along,f,a0)
            # A continuous diagonal tucked on one side of each fold.
            z1=u+.28*side+.018*np.sin(21*y+ang)+phase
            z2=u-.24*side+.025*np.sin(14*y-ang)-phase
            extension=ease(u1[1],.05,.225)
            amp=amount*(.407+.49*ease(bend,-.55,.42))
            amp*=1.-extension*.47*ease(bend,.37,-.31)
            drape=(.007*bell(z1,-.161,.021)-.006*bell(z1,-.179,.013)
                    +.009*bell(z2,-.094,.018)-.008*bell(z2,-.112,.014)
                    +.009*bell(z1,-.053,.016)-.008*bell(z1,-.035,.011)
                    +.010*bell(z2,.022,.019)-.007*bell(z2,.003,.015)
                    +.008*bell(z1,.078,.019)-.007*bell(z1,.057,.012)
                    +.007*bell(z2,.123,.022)-.005*bell(z2,.107,.012))
            drape*=amp*full*(.69+.12*sign*sin(self.k*2.1+ang))
            drape+=.0027*full*np.sin(76*t+38*y+ang)*bell(t,.145,.081)
            # A bias crease with uneven hem and one long vertical pull. The
            # remaining elbow wrinkles meet the crease on its inside only.
            bias=side+.27*t+.032*y
            pull=np.sin(74*bias+12*t+1.42*sin(ang))
            pull+=.57*np.sin(117*bias-24*t+ang+1.84*np.sin(17*t+ang))
            drape+=full*.0034*pull*bell(t,.112,.092)
            drape+=full*.0034*bell(u+.64*side,.023,.014)*ease(bend,-.64,.67)
            drape+=.0055*bell(seam,.032,.03)*np.sin(78*t+36*y+1.2*sign)
            drape*=1.-.23*extension
            d+=n*drape[:,None]*1.07
            # Retain clearance over the clavicle and exposed deltoid.
            guard=ease(z,-.126,-.058)
            loss=np.minimum(dot(d,n)+.004,0.)
            d-=n*(loss*guard)[:,None]
            self.offset[idx]+=d*(s*safe)[:,None]
            self.breath[idx]=n*(.148*s*safe*drape)[:,None]
            self.crease[idx,2]=np.minimum(seam,.19)
        moving=size(self.offset)>2.e-7
        e=faces[:,[0,1,1,2,2,0]].reshape(-1,2)
        edges=np.vstack((e,e[:,::-1]))
        def average(o):
            a,b=edges.T
            return np.column_stack([np.bincount(a,v[b],len(self.v)) for v in o.T])/np.maximum(1.,np.bincount(a,None,len(self.v)))[:,None]
        pos=self.v+self.offset
        mu=np.where(armsum>.84,.138,.193)*moving*ease(abs(self.rest[:,0])/s,.121,.174)
        if self.k in (135,146):
            mu+=.13*moving*ease(armsum,.74,.94)
        for k in range(2):
            d=average(pos)-pos
            pos+=d*mu[:,None]
        self.offset=pos-self.v

    def lapels(self):
        if not self.coat:return
        ids=self.points('lapel')
        assert len(ids)==376
        s=self.scale
        rot=self.bones[3,:3,:3]
        pivot=self.bones[3,:3,3]
        chest=(self.v+self.offset-pivot)@rot/s
        for j,sign in ((0,-1),(1,1)):
            panel=ids[j*176:j*176+66].reshape(22,3)
            pipe=ids[j*176+66:(j+1)*176].reshape(22,5)
            src=chest[panel]
            inner=src[:,0].copy()
            inner[:,0]-=.0028*sign
            inner[:,1]-=.0029
            inner[-1,0]=.066*sign
            inner[-1,2]+=.020
            inner[-1,1]-=.001
            inner[-2,0]=.068*sign
            u=np.arange(22)/21.
            outer=inner.copy()
            spread=(.059+.007*sin(self.i*2.11))*(1+.038*sign)
            outer[:,0]+=sign*(.009+spread*u*1.13)
            outer[:,2]-=.011*u*(1-u)
            # A real notch, one folded corner and a return across the
            # shoulder. The old collar doubled back through itself here.
            lift=inner[-1,2]-.518
            edge=np.array([[.127,.436],[.103,.443],[.124,.457],[.119,.484],
                           [.112,.512],[.087,.547]])
            edge[:,1]+=lift
            outer[16:,0]=edge[:,0]*sign
            outer[16:,2]=edge[:,1]
            outer[:,1]=np.interp(outer[:,2],inner[:,2],inner[:,1])
            outer[:,1]+=np.linspace(.001,.008,22)
            outer[-1,1]+=.035
            outer[-2,1]+=.013
            outer[:,1]-=.0067
            # Keep each lip clear of the shoulder in the actual pose.
            sleeve=self.points('cloth')
            test=chest[sleeve[self.w[sleeve,7]+self.w[sleeve,14]<.6]];test=test[(test[:,1]>-.196)&(test[:,0]*sign>.052)&(test[:,1]<-.019)&(test[:,2]>.285)]
            for i in range(12,22):
                dist=size((test-outer[i])[:,[0,2]])
                clearance=np.min(test[:,1]+.78*dist)-.009
                outer[i,1]=min(outer[i,1],clearance)
            mid=(inner+outer)*.5
            mid[:,1]-=.0082*np.sin(u*pi*.939)**.74
            mid[:,2]+=.0014*np.sin(2.*pi*u)
            # Mould the roll across each side with a light iron.
            for q in (inner,mid,outer):
                for rep in range(3):
                    q[1:14,1]=.5*q[1:14,1]+.25*(q[:13,1]+q[2:15,1])
            dest=np.stack((inner,mid,outer),axis=1)
            d=(dest-src)@rot.T*s
            self.offset[panel]=d
            self.offset[pipe]=d[:,2:3]
            self.pattern[panel,0]=np.array([.0,.5,1.])
            self.pattern[panel,1]=u[:,None]
            self.pattern[pipe,0]=1.
            self.pattern[pipe,1]=u[:,None]
            sway=(.0012*bell(u,.72,.25)*sign)[:,None]
            self.breath[panel,1]=-sway*np.array([0.,.55,1.])
            self.breath[pipe,1]=-sway
        # Roll the top of the breast welt over the pocket square.
        pocket=ids[352:].reshape(-1,2)
        self.offset[pocket[:,1]]-=rot[:,1]*.0034*s
        self.offset[pocket[:,0]]-=rot[:,1]*.0006*s
        self.pattern[pocket,0]=np.array([0.,1.])
        self.pattern[pocket,1]=.56

    def head(self):
        i=self.i
        pitch=([.041,-.117,.067,-.058,.156,-.085,.043,-.061,.051,.035,-.097,.129][i]
               if self.female else .019*cos(i))
        tilt=([-.02,.07,.035,.045,.112,.039,.081,-.066,.018,.076,-.029,.111][i]
               if self.female else .042)
        self.origin=np.array([0.,self.sk[5,1,1]-.011,self.meta['height']-self.meta['hip'][2]])
        self.axis=turn(1,pitch)@turn(0,tilt)
        self.extra=Trimmings()
        if self.style!='none':
            self.hat()
            self.hatband()
        if self.female:self.knot()
        self.sidehair()

    def block(self,p):
        """Curl the brim around a steam block, moving the stitched binding too."""
        x,y,z=p.T
        r=np.hypot(x,y*.881)
        phi=np.arctan2(y*.881,x)
        taper=ease(r,.103,.153)
        binding=ease(z,-.025,-.048)
        edge=taper*binding
        mode=self.style
        if mode=='silk':
            # Worn stovepipe. Curl at the ears, a slight dip above the brow.
            top=ease(z,-.018,.112)
            wid=.973-.092*edge-.019*top+.071*bell(z,.038,.037)
            u=x*wid
            v=y*(.977-.088*edge-.036*top+.023*bell(z,.031,.037))
            h=-.05+(z+.05)*(.832 if self.k==136 else .769)
            h+=edge*(.010*np.cos(2*phi)+.005-.0013*np.sin(phi*3))
        elif mode=='bowler':
            u=x*(.969-.073*edge)
            v=y*(.985-.065*edge)
            h=z*.956-.0012+edge*(.009*np.cos(phi*2)+.002*np.sin(phi))
        else:
            s=.95 if self.female else 1.
            a=self.i*1.826
            u=x*(.976-.044*edge*(2.-s))
            v=y*(.983-.027*edge)
            if self.female:
                h=z+edge*(.013*np.cos(2*phi-a)+.005*np.sin(3*phi+.18*a)+.008*np.sin(phi+.11*a))
                h+=ease(z,-.049,.061)*(.0037*sin(a)+.004*ease(r,.008,.081)*np.cos(phi-.7*a))
            else:
                h=z+edge*(.0036*np.cos(2.*phi)+.0016*np.sin(3*phi-1.1))
                h+=ease(z,-.043,.031)*(.002*ease(r,.008,.081)*np.cos(phi-.7*a))
        c=np.column_stack((u,v,h))
        # All parts, including any plumes and the picot beneath the rim,
        # receive the identical eccentricity and cant.
        phase=self.k*2.879
        c[:,0]+=.003*np.sin(phase)*ease(z,-.052,.053)
        cant=.033*cos(phase)
        return c@turn(1,cant).T

    def headpoint(self,p):
        return self.origin+self.scale*p

    def worldhat(self,p):
        return self.headpoint(self.block(p)@self.axis.T)

    def hat(self):
        s=self.scale
        idx=self.points('hat')
        hair=self.points('hairbase')
        end=int(hair.min()) if len(hair) else len(self.bind)
        assert end>idx[-1]
        use=np.arange(int(idx.min()),end)
        assert np.min(self.w[use,5])>.995
        q=(self.bind[use]-self.origin)@self.axis/s
        self.fixed[use]=self.worldhat(q)-self.bind[use]
        self.pattern[use]=q
        if self.female:
            self.blossoms(idx.min()+680)
        # Only the vane tips answer the draught. The crown and stitched rim
        # keep their attachment to the skull.
        if self.female:
            plume=ease(q[:,2],.053,.132)*ease(abs(q[:,0]),.104,.142)
            self.air[use]=plume[:,None]*np.array([.003,.0052,-.0025])
        local=(self.trim0-self.origin)@self.axis/s
        trim=self.details('edge','braid','lace','pearl')
        radial=np.hypot(local[:,0],local[:,1]*.89)
        mask=(radial>.130)&(local[:,2]<.01)&(local[:,2]>-.107)&(self.det['w'][:,5]>241)
        fringe=trim[mask[trim]]
        assert len(fringe)>=600
        self.fixtrim[fringe]=self.worldhat(local[fringe])-self.trim0[fringe]

    def blossoms(self,start):
        # Reduce the smooth buds to a foundation for crinkled silk petals.
        # Preserve the centres and existing arrangement on each chapeau.
        rng=self.rng
        for j in range(4+self.i%3):
            idx=np.arange(start+240*j,start+240*(j+1))
            bud=(self.bind[idx]-self.origin)@self.axis/self.scale
            org=bud[:200].mean(axis=0)
            assert .094<size(org[:2])<.15
            petal=org+(bud-org)*[.82,.93,.83]
            self.fixed[idx]=self.worldhat(petal)-self.bind[idx]
            if self.k not in HERO:continue
            for k in range(9):
                a=k*2.39996+j
                span=.024+rng.uniform(-.006,.009)
                dist=np.array([cos(a),.12*sin(a),sin(a)])
                tangent=np.array([-sin(a),0.,cos(a)])
                t,d=np.meshgrid(np.linspace(.0,1.,5),np.linspace(-1.,1.,5),indexing='ij')
                width=(.11+.37*t)*d
                radius=span*(.21+.89*t-.177*width**2+.045*np.sin(d*5.4+2.3*k))
                depth=.012*(1.-t*.23)-.0051*d*d+.0017*np.sin(t*5.-d*9.+a)
                pts=org+radius[:,:,None]*dist+span*width[:,:,None]*tangent
                pts[:,:,1]-=depth
                color=['ribbon','ribbonLift','ribbonEdge','ribbonLift'][(j+k)%4]
                if (j+self.i)%2==0:color='flower' if k%3 else 'flowerShade'
                self.extra.sheet(self.worldhat(pts.reshape(-1,3)).reshape(5,5,3),color)

    def hatband(self):
        # Folded grosgrain ribbon. Pairs of loops share a pinched knot, with
        # just enough space between the two silk surfaces to catch a shadow.
        band=self.extra
        female=self.female
        silk=self.style=='silk'
        if self.style=='bowler':
            rx,ry,z=.111,.129,-.043
        elif silk:
            rx,ry,z=.112,.133,-.031
        else:
            rx,ry,z=.108,.128,-.032
        bheight=.014 if silk or self.style=='bowler' else .018
        k=self.k
        t=np.linspace(0.,TAU,85)
        count=2 if not female else 1
        for idx in range(count):
            level=bheight*(.81 if idx else -.82)
            ox,oy=.0014,.0014
            if silk:
                ox=oy=(.003 if idx==0 else .0003)
            elif self.style=='bowler':ox=oy=.0013
            else:ox,oy=(.0024,.0033) if idx==0 else (.0002,-.002)
            wav=.00072*np.sin(3.*t+.7*self.i)+.00023*np.sin(10*t)
            pts=np.column_stack(((rx+ox)*np.sin(t),-(ry+oy)*np.cos(t),z+level+wav))
            band.tube(self.worldhat(pts),.00112 if k in (134,135) else .00082,
                      'ribbonEdge' if idx==0 else 'ribbonLift',5)
        if k==135:
            # Narrow additional stripe on the boater.
            pts=np.column_stack(((rx+.0016)*np.sin(t),-(ry+.0016)*np.cos(t),z+.002+wav))
            band.tube(self.worldhat(pts),.0018,'ribbonGold',6)
        a={134:-.98,135:.95,136:-1.08,137:.89,138:-.88,140:-1.31}.get(k,1.22 if k%2 else -1.24)
        span=(.333 if female else .241)*(1+.13*sin(k*1.14))
        h=.024 if female else .013
        def wrap(angle,height,depth):
            return self.worldhat(np.column_stack(((rx+depth)*np.sin(angle),-(ry+depth)*np.cos(angle),z+height)))
        for sign in [-1.,1.]:
            f,u=np.meshgrid(np.linspace(.0,1.,12),np.linspace(.0,TAU,18,endpoint=False),indexing='ij')
            v=np.sign(np.sin(u))*np.abs(np.sin(u))**.67
            o=np.sign(np.cos(u))*np.abs(np.cos(u))**.69
            depth=.006+.006*o*(.28+.72*f)+.0045*np.sin(f*pi)+.0018*np.sin(8*v+3*f+sign)*(.99-.72*f)
            height=h*(.49+.52*f)*v+.196*h*f*sign
            angle=a+span*sign*(.16+.91*f+.09*v)
            grid=wrap(angle.ravel(),height.ravel(),depth.ravel()).reshape((*f.shape,3))
            band.sheet(grid,'ribbon',close=True,reverse=sign>0)
            edge=np.vstack((grid[-1],grid[-1,0]))
            band.tube(edge,.00098,'ribbonEdge',4)
        t=np.linspace(0.,TAU,24,endpoint=False)
        q=np.linspace(-.76,.76,8)
        pts=np.stack([wrap(a+.081*np.cos(t)+.018*u,h*(u+.11*np.cos(2*t)),.007+.0092*np.sin(t)+.002*np.sin(7.*u+2.*t)) for u in q])
        band.sheet(pts,'ribbonLift',close=True)
        if female and k in (130,134,137,141,145):
            self.plume(a,rx,ry,z)
        if female:
            pin=wrap(np.array([a-.08,a-.01]),np.array([-.014,.022]),np.array([.011,.017]))
            band.tube(pin,.00093,'metal',5)
            band.ellipse(pin[-1],[.0049,.0046,.0058],'pearl',10)

    def plume(self,a,rx,ry,z):
        # The vanes overlap like shingles and separate towards the bent tip.
        sign=1 if a>0 else -1
        length={130:.135,134:.141,137:.092,141:.168,145:.131}[self.k]
        def feather(u,d):
            w=np.maximum(.0,np.sin(pi*u))**.63
            height=z+length*(u-.43*u**4)
            height+=.018*w*d
            y=-(ry+.012)*cos(a)+length*(.19*u+.67*u*u)
            y+=.012*d*w
            x=(rx+.011)*sin(a)+sign*(.039*np.sin(1.7*u)-.016*d*w+.016*u)
            return self.worldhat(np.column_stack((x,y,height)))
        u=np.linspace(0.,1.,29)
        sway=np.column_stack((.0067*u**2,.0058*u**2,-.004*u**2))
        self.extra.tube(feather(u,.0),.00136*(1.-.89*u),'ribbonEdge',5,sway)
        for side in [-1,1]:
            for j in range(23):
                f=(j+.37)/24
                spread=.8+.14*cos(j*2.54)
                if j in (2,17,19):spread-=.23
                u,w=np.meshgrid(np.linspace(f,f+.046,3),np.linspace(.0,1.,4),indexing='ij')
                t=u+.125*w*(1-u)
                pts=feather(t.ravel(),side*spread*w.ravel()).reshape((*u.shape,3))
                air=t[:,:,None]**2*np.array([.0067,.0058,-.004])
                self.extra.sheet(pts,'ribbon' if j%5 else 'ribbonLift',air=air)

    def knot(self):
        # Roll the stacked original rings into a single foundation. The
        # visible wavy locks then follow its twist to the central hairpin.
        idx=self.points('hairbase')
        pts=(self.bind[idx]-self.origin)/self.scale
        ctr=np.array([.008*cos(self.i),.094,-.121+.008*sin(self.i*.8)])
        self.knotcentre=ctr
        radii=np.array([.067,.056,.049])*(.896+.063*cos(self.i*1.59))
        self.knotradius=radii
        q=unit((pts-[0.,.095,-.093])/[.072,.063,.066])
        dst=ctr+q*radii*.903
        self.fixed[idx]=self.headpoint(dst)-self.bind[idx]
        rng=self.rng
        locks=37 if self.k in HERO else 23
        a=np.linspace(0.,pi,24)
        for j in range(locks):
            phi=j*TAU/locks+rng.uniform(-.073,.073)
            az=phi+1.32*np.cos(a)+.093*np.sin(4*a+phi*3)
            w=np.cos(a)
            ly=.976+.046*np.sin(3*a+phi*5)
            def strand(wobble,off):
                ang=az+wobble
                pts=np.column_stack((np.sin(a)*np.cos(ang),w,np.sin(a)*np.sin(ang)))
                return self.headpoint(ctr+(ly+off)[:,None]*radii*pts)
            r=(.00097+.0042*np.sin(a)**.69)*rng.uniform(.88,1.21)
            col=['deep','lock','lock','warm'][j%4]
            self.extra.tube(strand(0.,0.),r,col,6)
            if self.k in HERO:
                self.extra.tube(strand(.066*np.sin(a*3),.078),r*.235,
                                'glint' if j%4==0 else 'warm',4)
        u=np.linspace(0.,1.,23)
        # Short flyaways break up the silhouette below the pinned roll.
        for j in range(7):
            a=rng.uniform(0.,TAU)+2.31*np.sin(u*2.4)
            l=.81+.39*np.sin(pi*u)
            p=self.headpoint(ctr+radii*l[:,None]*np.column_stack((np.sin(a),.12+u*.38,np.cos(a))))
            air=(np.sin(pi*u)**2)[:,None]*np.array([.0014,.0011,.0023])
            self.extra.tube(p,.00065*ease(u,1.,.48),'warm',3,air)

    def hairpart(self):
        # Trace the exposed cap of the uncovered gentleman exactly. The two
        # banks of hair cross the crown from the part, and finish in the
        # underlying groom so that the tips cannot float above the scalp.
        faces=self.triangles('hair')
        hair=(self.bind[faces]-self.origin)/self.scale
        hair=hair[hair[:,:,2].max(1)>-.106]
        rng=self.rng
        def scalp(x,y):
            a,b,c=hair.transpose(1,0,2)
            v=b-a
            w=c-a
            den=v[:,0]*w[:,1]-v[:,1]*w[:,0]
            ok=abs(den)>1.e-11
            den=np.where(ok,den,1.)
            dx=x[:,None]-a[:,0]
            dy=y[:,None]-a[:,1]
            u=(dx*w[:,1]-dy*w[:,0])/den
            t=(dy*v[:,0]-dx*v[:,1])/den
            valid=(u>=0.)&(t>=0.)&(u+t<=1.)&ok
            height=a[:,2]+v[:,2]*u+w[:,2]*t
            z=np.where(valid,height,-1.).max(axis=1)
            valid=z>-.111
            if valid.sum()<12:return None
            return np.interp(np.arange(len(x)),np.flatnonzero(valid),z[valid])
        t=np.linspace(.0,1.,24)
        soft=np.sin(t*pi)
        for sign in (-1,1):
            for j in range(45):
                u=(j+rng.uniform(.06,.96))/45.
                y0=-.077+.142*u
                x0=-.021+.004*sin(u*3.)
                y1=-.036+.116*u
                x1=sign*(.072-.029*(u-.43)**2)
                x=blend(x0,x1,t)+.0031*soft*np.sin(7*t+4*u)
                y=blend(y0,y1,t)-.014*soft+.003*np.sin(10*t+j*.32)*soft
                z=scalp(x,y)
                if z is None:continue
                z[1:-1]=.22*z[:-2]+.56*z[1:-1]+.22*z[2:]
                z-=.0035
                z+=soft*(.008+.0028*np.sin(9*u+6*t)+.0013*np.sin(24*t+u*11.))
                r=(.0003+.00216*soft**.6)*rng.uniform(.83,1.23)
                col=['deep','lock','warm','lock','lock','deep'][j%6]
                self.extra.tube(self.headpoint(np.column_stack((x,y,z))),r,col,5)

    def sidehair(self):
        hair=self.extra
        rng=self.rng
        # Combed locks across the temples. Narrow slips wrap behind each
        # ear, with a few loose hairs against the nape.
        woman=self.female
        count=(23 if woman else 19) if self.k in HERO else 11
        q=np.linspace(0.,1.,18)
        if self.style=='none':
            self.hairpart()
        for sign in (-1.,1.):
            for j in range(count):
                f=(j+.21+rng.uniform(-.75,.75))/count
                p=rng.uniform(.0,TAU)
                if woman:
                    z=-.085-.046*f+(.021+.008*cos(p))*np.sin(q*pi)+.0058*np.sin(11.*q+p)-.004*q
                    y=-.048+.137*q+.011*(f-.5)
                    x=.0805+.009*np.sin(q*pi)-.017*q-.021*q**4+.0026*np.sin(9*q+p)
                    x-=.011*ease(q,.24,.0)
                else:
                    z=-.074-.046*f+(.015+.007*cos(p))*np.sin(q*pi)-.016*q+.0038*np.sin(10*q+p)
                    y=-.056+.121*q+.009*f
                    x=.080+.004*np.sin(6*q+p)-.027*q**4-.016*ease(q,.24,.0)
                    if self.meta['hair']=='short04':y-=.009
                path=self.headpoint(np.column_stack((x*sign,y,z)))
                tint=['deep','lock','warm','lock','deep','glint'][j%6]
                r=(.00025+.00262*np.sin(q*pi)**.57)*rng.uniform(.82,1.12)
                if not woman:r*=.60
                hair.tube(path,r,tint,5)
            # A narrow broken curl descending toward the ear.
            for j in range(8 if woman else 4):
                phase=j*.72
                y=-.044+.008*np.sin(7.2*q+phase*.26)+.009*q
                x=.075+.008*np.sin(q*pi)+.0037*np.sin(q*7+phase)
                z=-.086-.067*q+.0056*np.sin(8*q+phase*.23)
                if not woman:
                    z+=.009*q
                    x-=.003
                    y+=.004*q
                r=(.00042+.00193*(1.-q)**.57)*rng.uniform(.74,1.13)
                path=self.headpoint(np.column_stack((x*sign,y,z)))
                air=(q**2)[:,None]*np.array([.001,.0014,.0018])*float(woman)
                hair.tube(path,r,('warm' if j%3==1 else 'lock'),4,air)

def turn(k,a):
    c=cos(a)
    s=sin(a)
    r=np.eye(3)
    u,v=(k+1)%3,(k+2)%3
    r[u,u]=r[v,v]=c
    r[u,v],r[v,u]=-s,s
    return r


class Trimmings:
    def __init__(self):
        self.points=[]
        self.air=[]
        self.tris=[]
        self.mi=[]
        self.mats=[]
        self.count=0

    def sheet(self,grid,material,close=False,reverse=False,air=None):
        rows,cols=grid.shape[:2]
        a=np.arange((rows-1)*cols).reshape(rows-1,cols)
        if not close:a=a[:,:-1]
        a=a.ravel()
        b=np.where(a%cols==cols-1,a-cols+1,a+1)
        tri=np.vstack((np.column_stack((a,b,b+cols)),np.column_stack((a,b+cols,a+cols))))
        if reverse:tri=tri[:,::-1]
        self.tris.append(tri+self.count)
        self.count+=rows*cols
        if material not in self.mats:self.mats.append(material)
        self.mi.append(np.full(len(tri),self.mats.index(material),np.int32))
        self.points.append(grid.reshape(-1,3))
        if air is None:air=np.zeros_like(grid)
        self.air.append(np.broadcast_to(air,grid.shape).reshape(-1,3))

    def tube(self,p,r,material,sides=5,air=None):
        p=np.asarray(p)
        r=np.maximum(np.asarray(r),.000044)
        d=unit(np.gradient(p,axis=0))
        # Choose a transported frame for a tight curl to avoid flips.
        u=np.zeros_like(p)
        a=np.eye(3)[np.argmin(abs(d[0]))]
        for i,t in enumerate(d):
            a=unit(a-t*np.dot(t,a))
            u[i]=a
        v=np.cross(d,u)
        t=np.arange(sides)*TAU/sides
        ring=u[:,None]*np.cos(t)[None,:,None]+v[:,None]*np.sin(t)[None,:,None]
        if air is not None:air=air[:,None]
        self.sheet(p[:,None]+r[...,None,None]*ring,material,close=True,air=air)

    def ellipse(self,origin,r,material,n):
        a=np.linspace(-1.55,1.55,8)
        t=np.arange(n)*TAU/n
        grid=np.stack([np.column_stack((np.cos(t)*cos(u),np.sin(t)*cos(u),np.full(len(t),sin(u)))) for u in a])
        self.sheet(origin+grid*r,material,close=True)


# Construction below runs in Blender only. The fitting and trimmings above can
# also be evaluated against sampled rig poses in the CPU measurement script.
try:
    import bpy
except ImportError:
    bpy=None
else:
    from mathutils import Matrix
    from finishes import (node,connect,calc,vec,rgb,noise,ramp,bump,bsdf,finish,
                          mat,basic,fastmesh,B,lin,scale,grained)
    from splash import start_nodes,output


CUT='Atelier • cut'
AIR='Atelier • movement'
WEAVE='Atelier • weave'
MOD='Fitting at the clock'
DETAIL='Atelier • millinery and hair '
RAIL='Clock gallery • turned collars and handrail fillets'
FITTING=930


def vertices(me):
    pos=np.empty((len(me.vertices),3),np.float32)
    me.vertices.foreach_get('co',pos.ravel())
    return pos


def attribute(me,tag,values):
    assert np.isfinite(values).all()
    a=me.attributes.new(name=tag,type='FLOAT_VECTOR',domain='POINT')
    assert a.name==tag and len(a.data)==len(values),(me.name,tag)
    a.data.foreach_set('vector',np.ascontiguousarray(values,np.float32).ravel())


def rest_vectors(f):
    """Rotate measured offsets back through dual-quaternion skinning.

    Positions remain those of the original mesh. Translations cancel for
    displacements, leaving only the normalized weighted real quaternion.
    """
    q=np.array([list(Matrix(b[:3,:3]).to_quaternion()) for b in f.bones])
    idx=np.flatnonzero(size(f.offset)>1.e-9)
    q0=f.w[idx]@q
    assert np.min(size(q0),initial=1.)>.66
    q0=unit(q0)
    a=q0[:,:1]
    axis=-q0[:,1:]
    for src,dst in ((f.offset,f.fixed),(f.breath,f.air)):
        v=src[idx]
        t=2.*np.cross(axis,v)
        dst[idx]+=v+a*t+np.cross(axis,t)
    return idx


def coords(f):
    """Transport thread directions around the arm and into the sleeve head."""
    s=f.scale
    p=f.rest/s
    labels=f.pattern
    garment=f.points('cloth','shirt')
    garment=garment[p[garment,2]<.634]
    x,y,z=p[garment].T
    labels[garment,0]=x+.0092*np.sin(8*z+5*x)+.027*y
    labels[garment,1]=z+.047*y+.002*np.sin(47.*x+12*z)
    labels[garment,2]=f.crease[garment,2]
    for j,side in ((7,1),(14,-1)):
        weight=f.w[garment,j:j+3].sum(1)
        use=garment[weight>.1]
        a,b,c=f.sk[j:j+3,0]/s
        axis=unit(b-a)
        along=dot(p[use]-a,axis)
        fore=dot(p[use]-b,unit(c-b))
        d=p[use]-(a+axis*along[:,None])
        radial=unit(np.cross(axis,[0.,1.,0.]))*side
        q=dot(d,radial)+.156*d[:,1]
        w=ease(weight[weight>.1],.12,.88)
        warp=side*(.188+q+.0013*np.cos(43*along+19*d[:,1]))
        weft=.481-blend(along,size(b-a)+fore,ease(fore,-.088,.085))
        labels[use,0]=blend(labels[use,0],warp,w)
        labels[use,1]=blend(labels[use,1],weft,w)
    if f.coat:
        ids=f.points('shirt')
        ids=ids[p[ids,2]<.61]
        x,y,z=p[ids].T
        height={135:.332,136:.304,129:.288}.get(f.k,.308+.025*sin(f.k*1.3))
        edge=z-height-abs(x)*.98+.011*np.cos(25*x)
        front=(abs(x)<.106)&(z>.115)&(z<.48)&(y<-.051)
        labels[ids,2]=np.where(front,edge,.22)
        labels[ids,0]=x
        labels[ids,1]=z


def schedule(socket,keys):
    for f,v in keys:
        socket.default_value=float(v)
        socket.keyframe_insert(data_path='default_value',frame=f)
    socket.default_value=0.


def motion_group(variant):
    title='Clock gallery • fabric movement '+str(variant+1)
    t,g=start_nodes(title)
    g.node.location=(-928,415)
    def named(name,y):
        a=node(t,'GeometryNodeInputNamedAttribute',-1072,y,data_type='FLOAT_VECTOR')
        connect(t,a,'Name',name)
        return a.outputs[0]
    cut=named(CUT,103)
    breeze=named(AIR,-252)
    strength=node(t,'ShaderNodeValue',-827,32)
    strength.label='While looking down'
    schedule(strength.outputs[0],[(GATE[0],0.),(GATE[1],1.)])
    sway=node(t,'ShaderNodeValue',-821,-271)
    sway.label='Draught and settling cloth'
    rng=np.random.default_rng(831*(1+variant))
    keys=[(751,0.)]
    sign=1. if variant%2 else -1.
    while keys[-1][0]<1440:
        keys.append((keys[-1][0]+int(rng.integers(18,44)),sign*rng.uniform(.27,.94)))
        sign*=-1.
    schedule(sway.outputs[0],keys)
    d=vec(t,'SCALE',cut,strength,-620,96)
    shift=vec(t,'SCALE',breeze,sway,-615,-218)
    total=vec(t,'ADD',d,shift,-391,43)
    setpos=node(t,'GeometryNodeSetPosition',-164,413)
    connect(t,setpos,'Geometry',g)
    connect(t,setpos,'Offset',total)
    output(t,setpos,108,413)
    t.animation_data.action.name=title
    return t


def fit_modifier(o,g):
    arm=next(j for j,m in enumerate(o.modifiers) if m.type=='ARMATURE')
    mod=o.modifiers.new(MOD,'NODES')
    mod.node_group=g
    if hasattr(o.modifiers,'move'):o.modifiers.move(len(o.modifiers)-1,arm)
    else:
        with bpy.context.temp_override(object=o,active_object=o):
            bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=arm)
    assert o.modifiers[arm]==mod
    o.data.update()


def appear(ob):
    for prop in ('hide_render','hide_viewport'):
        for f,value in ((744,True),(745,False)):
            setattr(ob,prop,value)
            ob.keyframe_insert(data_path=prop,frame=f,group='Gallery pass')
    ob.animation_data.action.name=ob.name+' • reveal'


def add_accessory(f,ob,g,look):
    batch=f.extra
    materials=[look.accessory(f,ob,key) for key in batch.mats]
    head=fastmesh(DETAIL+str(f.k),np.vstack(batch.points),np.vstack(batch.tris),
                  np.concatenate(batch.mi),True,None,materials,ob.users_collection[0])
    head.parent=ob.parent
    head['Fitted to']=ob.name
    head.cycles.use_deform_motion=True
    head.visible_volume_scatter=False
    vg=head.vertex_groups.new(name='Head')
    vg.add(list(range(len(head.data.vertices))),1.,'REPLACE')
    mod=head.modifiers.new('Pinned to head','ARMATURE')
    mod.object=head.parent
    mod.use_deform_preserve_volume=True
    if np.any(np.vstack(batch.air)):
        attribute(head.data,AIR,np.vstack(batch.air))
        fit_modifier(head,g)
    appear(head)
    return head


def shader_gate():
    name='Clock gallery • surface detail'
    t=bpy.data.node_groups.new(name,'ShaderNodeTree')
    t.interface.new_socket(name='Amount',in_out='OUTPUT',socket_type='NodeSocketFloat')
    p=node(t,'ShaderNodeValue',-174,221)
    p.label='While looking down'
    schedule(p.outputs[0],[(GATE[0],0.),(GATE[1],1.)])
    out=node(t,'NodeGroupOutput',153,226)
    connect(t,out,0,p)
    t.animation_data.action.name=name
    return t


class Textiles:
    def __init__(self):
        self.gate=shader_gate()
        self.groups={}
        self.trims={}
        self.slots={}

    def accessory(self,f,o,key):
        if key in ('deep','lock','warm','glint'):
            tone=int(o.material_slots[f.mat.index('hair')].material.name.rsplit(' / ',1)[1].split('.')[0])
            colors=[['#16100f','#281915','#3b2217','#583324'],
                    ['#0d0b0c','#171416','#241b19','#38251d'],
                    ['#211311','#38261d','#4b3323','#65452c'],
                    ['#2d1914','#41231a','#57311e','#714429']]
            color=colors[tone][('deep','lock','warm','glint').index(key)]
            group='Combed hair'
            rough=.383
            metal=.025
            coat=.095
        elif key in ('metal','pearl','ribbonGold'):
            color={'metal':'#c9974f','pearl':'#efdebd','ribbonGold':'#b48648'}[key]
            group='Hat pins' if key!='ribbonGold' else 'Thread'
            rough=.24 if key!='ribbonGold' else .47
            metal=.82 if key=='metal' else .113
            coat=.19
        elif key in ('flower','flowerShade'):
            color={'flower':'#e8d0b7','flowerShade':'#b5947a'}[key]
            group='Silk petals'
            rough=.64
            metal=.0
            coat=.016
        else:
            # Silk accents pick up the colour of the original ribbon.
            base=o.material_slots[f.mat.index('ribbon')].material.diffuse_color[:3]
            depth=scale(base,{'ribbon':1.06,'ribbonEdge':.51,'ribbonLift':1.56}[key])
            color=tuple(round(x,4) for x in depth)
            group='Silk ribbon'
            rough=.37
            metal=.04
            coat=.082
        ident=(group,color)
        if ident not in self.trims:
            m,t=mat('Atelier • '+group,color)
            b=bsdf(t,color,rough,metal,coat=coat,spec=.358)
            connect(t,b,'Anisotropic',.366)
            connect(t,b,'Sheen Weight',.044 if group=='Combed hair' else .142)
            finish(t,b)
            self.trims[ident]=m
        return self.trims[ident]

    def textile(self,kind):
        if kind in self.groups:return self.groups[kind]
        t=bpy.data.node_groups.new('Atelier • '+kind,'ShaderNodeTree')
        for name,typ in [('Dyed','Color'),('Finish','Float'),('Normal','Vector'),('Tint','Color'),
                         ('Warp','Float'),('Check','Float'),('Reed','Float')]:
            t.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocket'+typ)
        for name,typ in [('Colour','Color'),('Finish','Float'),('Normal','Vector')]:
            t.interface.new_socket(name=name,in_out='OUTPUT',socket_type='NodeSocket'+typ)
        ctrl=node(t,'NodeGroupInput',-3489,904)
        orig,rough,norm,tint,warp,check,reed=ctrl.outputs[:7]
        source=node(t,'ShaderNodeAttribute',-3489,215,attribute_name=WEAVE).outputs['Vector']
        axis=node(t,'ShaderNodeSeparateXYZ',-3231,215)
        connect(t,axis,0,source)
        x,y,z=axis.outputs[:3]
        gate=node(t,'ShaderNodeGroup',-185,1285,node_tree=self.gate)
        raw=node(t,'ShaderNodeTexCoord',-3490,-995).outputs['Generated']
        variation=noise(t,raw,202.,1.8,.58,-3240,-967)
        fiber=calc(t,'MULTIPLY_ADD',variation,.061,.966,x=-2814,y=-997)
        def mul(a,b,i,j):return calc(t,'MULTIPLY',a,b,x=i,y=j)
        def add(a,b,i,j):return calc(t,'ADD',a,b,x=i,y=j)
        def ma(a,b,c,i,j):return calc(t,'MULTIPLY_ADD',a,b,c,x=i,y=j)
        def period(v,p,i,j):
            phase=mul(v,p,i,j)
            return calc(t,'COSINE',phase,x=i+192,y=j)
        def ridge(v,p,i,j):
            c=period(v,p,i,j)
            q=calc(t,'MAXIMUM',c,0.,x=i+396,y=j)
            return calc(t,'POWER',q,3.6,x=i+601,y=j)
        def line(v,d,i,j):
            a=calc(t,'ABSOLUTE',v,x=i,y=j)
            b=ma(a,-1./d,1.,i+198,j)
            return calc(t,'MAXIMUM',b,0.,x=i+405,y=j)
        if kind in ('Worsted','Cotton','Bodice'):
            base=rgb(t,'MULTIPLY',orig,tint,1.,-2857,967)
            # One folded seam, with a narrow highlight along its raised lip.
            dart=line(z,.0051,-2781,-405)
            rolled=line(add(z,-.006,-3003,-675),.0068,-2781,-675)
            shadow=ma(dart,-.56,1.,-2166,-441)
            seam=ma(rolled,.21,shadow,-1950,-514)
            first=mul(ridge(x,reed,-2901,432),warp,-2088,478)
            second=mul(ridge(y,reed,-2901,195),check,-2088,197)
            if kind=='Bodice':
                # Small woven lozenges rather than a printed flat colour.
                angle=period(add(x,y,-2651,739),357.,-2450,739)
                counter=period(calc(t,'SUBTRACT',x,y,x=-2651,y=-73),357.,-2450,-73)
                lozenge=mul(angle,counter,-1912,664)
                second=ma(lozenge,.091,second,-1717,407)
            weave=add(first,second,-1447,345)
            stock=mul(add(weave,1.,-1244,407),seam,-1027,406)
            detail=mul(stock,fiber,-813,433)
            c=rgb(t,'MULTIPLY',base,detail,1.,-502,903)
            relief=add(mul(weave,.32,-1171,-218),seam,-919,-174)
            distance=.0031
            gain=.47
            r=ma(variation,.171,.486 if kind=='Worsted' else .521,-853,-478)
        elif kind=='Waistcoat':
            # Narrow cotton tucks emerge above the V of the waistcoat.
            xx=calc(t,'ABSOLUTE',x,x=-2995,y=753)
            placket=line(xx,.017,-2789,748)
            buttonline=line(add(xx,-.011,-2991,474),.0031,-2789,475)
            tuck=period(x,827.,-2728,187)
            crease=ma(tuck,.093,1.,-2254,182)
            crisp=ma(buttonline,-.32,crease,-1924,361)
            shirt=rgb(t,'MULTIPLY',orig,crisp,1.,-1647,707)
            jac=period(add(x,y,-2844,-143),401.,-2619,-134)
            weft=period(calc(t,'SUBTRACT',x,y,x=-2844,y=-360),398.,-2619,-367)
            rep=ma(mul(jac,weft,-2209,-163),check,1.,-1997,-161)
            brocade=rgb(t,'MULTIPLY',tint,rep,1.,-1645,85)
            overlap=calc(t,'LESS_THAN',z,.0,x=-1848,y=511)
            shadow=line(z,.0078,-2658,-680)
            lip=line(add(z,.0079,-2884,-917),.0053,-2658,-917)
            roll=ma(lip,.31,ma(shadow,-.5,1.,-2016,-612),-1752,-674)
            c0=rgb(t,'MIX',shirt,brocade,overlap,-1244,712)
            c=rgb(t,'MULTIPLY',c0,roll,1.,-548,901)
            relief=ma(placket,.37,add(crisp,roll,-1146,-163),-885,-74)
            distance=.0038
            gain=.46
            r=ma(overlap,-.145,.636,-609,-435)
        elif kind=='Satin facing':
            edge=line(add(x,-.925,-2914,440),.121,-2685,432)
            binding=ma(edge,.37,.904,-2042,465)
            c0=rgb(t,'MULTIPLY',orig,tint,1.,-1888,915)
            c=rgb(t,'MULTIPLY',c0,binding,1.,-597,903)
            relief=ma(variation,.159,binding,-1087,-83)
            distance=.0026
            gain=.32
            r=ma(variation,.149,.386,-922,-448)
        elif kind in ('Split straw','Silk plush'):
            # Concentric plait in the brim, horizontal reeds on the crown.
            xy=vec(t,'MULTIPLY',source,(1.,.868,0.),-2979,457)
            radial=vec(t,'LENGTH',xy,None,-2733,434)
            thread=period(z,1127.,-2510,88)
            rings=period(radial,1313.,-2468,469)
            brim=ma(radial,37.,-3.93,-2479,-367)
            brim.node.use_clamp=True
            h=rgb(t,'MIX',thread,rings,brim,-1981,392)
            plait=ma(h,.172 if kind=='Split straw' else .027,1.,-1542,382)
            band=rgb(t,'MULTIPLY',orig,tint,1.,-1595,926)
            c=rgb(t,'MULTIPLY',band,plait,1.,-569,924)
            relief=ma(variation,.48,plait,-1139,-141)
            distance=.0023 if kind=='Split straw' else .00096
            gain=.48
            r=ma(variation,.164,.472 if kind=='Split straw' else .268,-884,-435)
        else:raise ValueError(kind)
        shade=rgb(t,'MIX',orig,c,gate,183,1032)
        delta=calc(t,'SUBTRACT',r,rough,x=-190,y=639)
        sheen=ma(delta,gate,rough,177,659)
        strength=mul(gate,gain,-171,-303)
        n=bump(t,relief,distance,strength,152,-21,norm)
        out=node(t,'NodeGroupOutput',611,861)
        for j,o in enumerate([shade,sheen,n]):connect(t,out,j,o)
        self.groups[kind]=t
        return t

    def stitch(self,ob,f,name,finish,tint=(1.,1.,1.),warp=.0,check=.0,period=.023):
        slot=ob.material_slots[f.mat.index(name)]
        assert slot.link=='OBJECT'
        ident=(slot.material.name,finish,tint,warp,check,period)
        if ident in self.slots:
            slot.material=self.slots[ident]
            return
        m=slot.material.copy()
        m.name='North gallery • '+finish+' '+str(f.k)
        t=m.node_tree
        bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        x,y=bs.location
        for n in t.nodes:
            if n.type in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL'):n.location.x+=408
        g=node(t,'ShaderNodeGroup',x+31,y+16,node_tree=self.textile(finish))
        g.width=262
        for j,key in enumerate(('Base Color','Roughness','Normal')):
            previous=bs.inputs[key].links[0].from_socket
            connect(t,g,j,previous)
            connect(t,bs,key,g.outputs[j])
        for j,val in enumerate((tint,warp,check,TAU/period),3):connect(t,g,j,val)
        self.slots[ident]=m
        slot.material=m

    def tailor(self,f,o):
        k=f.k
        # This change of stock is limited to the owner's object-linked slots.
        # Shared background instances of the same cut keep their materials.
        if f.female:
            self.stitch(o,f,'cloth','Bodice',(1.035,.983,.963),-.046,.067,.026+.002*(k%4))
        else:
            col,warp,check,pitch={
                135:((1.033,.916,.836),-.217,-.143,.0296),
                136:((.421,.654,1.015),.473,.0,.0187),
                131:((.887,.95,1.068),-.278,.0,.0142),
                129:((.932,.861,.784),.126,.13,.032),
                133:((.912,.917,1.09),.26,.0,.0198),
                144:((1.094,.985,.932),.184,.122,.025),
                146:((.64,.784,.962),.31,.0,.023)
            }.get(k,((1.,1.,1.),.126,.0,.0217))
            self.stitch(o,f,'cloth','Worsted' if f.coat else 'Cotton',col,warp,check,pitch)
            if f.coat:
                self.stitch(o,f,'lapel','Satin facing',tuple(x*.844 for x in col))
                vest={129:'#46322a',133:'#483a32',135:'#826143',136:'#2c3640',
                      139:'#69483e',142:'#332528',144:'#62493b',146:'#373031'}[k]
                self.stitch(o,f,'shirt','Waistcoat',vest,.0,.17 if k==136 else .27)
        if f.style!='none':
            straw=f.style in ('straw','broad')
            tint={135:(1.039,.889,.691),134:(1.061,.998,.871),136:(.77,.846,1.08),
                  131:(1.14,.993,.893)}.get(k,(1.,1.,1.))
            self.stitch(o,f,'hat','Split straw' if straw else 'Silk plush',tint)


def polished():
    m,t=mat('Clock gallery • hand-rubbed rail','#713319')
    p=node(t,'ShaderNodeTexCoord',-1632,393).outputs['Object']
    v=vec(t,'MULTIPLY',p,(.74,6.3,15.8),-1423,381)
    n=noise(t,v,3.76,2.6,.61,-1195,397)
    fine=noise(t,v,21.7,1.9,.59,-1203,-4)
    tawny=ramp(t,n,[(.196,'#451c10'),(.47,'#783118'),(.692,'#8a3c1d'),(.827,'#a3552f')],-855,589)
    wood=rgb(t,'MULTIPLY',tawny,calc(t,'MULTIPLY_ADD',fine,.71,.64,x=-837,y=225),1.,-442,609)
    rough=calc(t,'MULTIPLY_ADD',n,.20,.204,x=-423,y=341)
    relief=bump(t,fine,.0012,.39,-373,-89)
    finish(t,bsdf(t,wood,rough,.026,relief,.204))
    return m


def balcony():
    """The front and lower return of the rail, below the visitors' fingers."""
    gallery=bpy.data.objects['Clapboard front • box bays and return cornice']
    b=B(RAIL,gallery.users_collection[0])
    gold=grained('Clock gallery • worn brass','#aa804b',.34,.738,.314,22.,.137,.0013,.172)
    dull=grained('Clock gallery • tarnish','#684427',.394,.635,.251,34.,.081,.001,.152)
    dark=basic('Clock gallery • slotted heads','#22150f',.51,.264)
    wood=polished()
    rng=np.random.default_rng(274513)
    y=79.632
    z=5.875
    for i in range(11):
        x=23.48+2.332*i
        main=i in (0,4,8,10)
        w=.14 if main else .102
        # A socket below each newel and a small turned fillet round the
        # turned finials already present on the four large posts.
        if main:
            b.lathe((x,y,z),[(.065,.064),(.076,.068),(.083,.062),(.086,.051),
                             (.094,.055),(.101,.054)],dull,32)
            b.col(x,y,z+.079,z+.083,.0675,gold,36)
        b.box((x,y,z+.045),(w+.039,w+.039,.007),dull)
        b.box((x,y,z+.0495),(w+.037,w+.037,.0029),gold)
        # Flush fishplates fixed to the face, with slotted brass screws.
        fy=y-.083-(.019 if main else 0.)
        b.box((x,fy,z-.003),(.107,.006,.034),dull)
        b.box((x,fy-.003,z-.003),(.092,.002,.025),gold)
        for dx in (-.037,.037):
            ox=x+dx
            oz=z-.003
            b.barrel((ox,fy-.003,oz),(ox,fy-.0063,oz),.0051,dull,13,.0044)
            a=rng.uniform(-1.21,1.21)
            offset=np.array([.0031*cos(a),0.,.0031*sin(a)])
            centre=np.array([ox,fy-.0064,oz])
            b.barrel(centre-offset,centre+offset,.00069,dark,5)
        if i==10:continue
        # Cross-grain variation and rolled edges on the wooden front.
        # The original upper contact plane is retained to the millimetre.
        left=x+.054
        right=x+2.332-.054
        b.box(((left+right)/2.,y-.0795,z-.004),(right-left,.0031,.043),wood)
        for dy,dz,r,m in [(-.079,-.024,.0046,wood),(-.067,-.034,.0088,wood),
                          (-.061,-.049,.0028,gold),(-.059,-.097,.0041,dull)]:
            b.barrel((x+.062,y+dy,z+dz),(x+2.332-.062,y+dy,z+dz),r,m,10)
        # Dark painted necks pick up light under the rail, clear of signs.
        for j in range(1,20):
            q=x+2.332*j/20
            b.box((q,y,z-.148),(.053,.053,.016),wood)
            b.box((q,y,z-.159),(.051,.051,.006),dull)
    rail=b.finish()
    appear(rail)
    return rail


def apply(sc):
    """Dress the existing gallery actors, retaining every original mesh."""
    records=json.loads((GEO/'close'/'silver.json').read_text())
    assert len(records)==18 and RAIL not in bpy.data.objects
    base_frame,sub=sc.frame_current,sc.frame_subframe
    db=bpy.data
    oldm,oldo=len(db.materials),len(db.objects)
    sc.frame_set(FITTING)
    deps=bpy.context.evaluated_depsgraph_get()
    fitted=[]
    # Make all pose measurements before adding any new modifiers.
    for k,d in records.items():
        owner=db.objects[d['name']]
        extra=db.objects['North gallery • dress details '+k]
        assert owner.parent==extra.parent
        ob=owner.evaluated_get(deps)
        rig=ob.parent
        bones=np.array([np.array(rig.pose.bones[vg.name].matrix@rig.data.bones[vg.name].matrix_local.inverted())
                        for vg in owner.vertex_groups])
        with np.load(GEO/'people'/(d['key']+'.npz')) as source, np.load(GEO/'close'/(d['file']+'.npz')) as detail:
            f=Fitting(int(k),dict(source),dict(detail),vertices(ob.data),
                      vertices(extra.evaluated_get(deps).data),bones)
        assert f.v.shape==f.bind.shape and f.dv.shape==f.trim0.shape
        f.shape()
        f.lapels()
        coords(f)
        f.head()
        rest_vectors(f)
        for key in ('skin','eye','brow','mouth','teeth'):
            ids=f.points(key)
            assert np.all(f.fixed[ids]==0.) and np.all(f.air[ids]==0.)
        assert np.max(size(f.fixed))<.137,(k,np.max(size(f.fixed)))
        fitted.append((owner,extra,f))
    look=Textiles()
    groups=[motion_group(i) for i in range(4)]
    count=0
    for owner,extra,f in fitted:
        g=groups[f.k%4]
        attribute(owner.data,CUT,f.fixed)
        attribute(owner.data,AIR,f.air)
        attribute(owner.data,WEAVE,f.pattern)
        fit_modifier(owner,g)
        if np.any(f.fixtrim):
            attribute(extra.data,CUT,f.fixtrim)
            fit_modifier(extra,g)
        look.tailor(f,owner)
        new=add_accessory(f,owner,g,look)
        count+=len(new.data.polygons)
    rail=balcony()
    sc.frame_set(base_frame,subframe=sub)
    bpy.context.view_layer.update()
    return dict(guests=len(fitted),objects=len(db.objects)-oldo,materials=len(db.materials)-oldm,
                millinery_triangles=count,balcony_faces=len(rail.data.polygons))
